from contextlib import asynccontextmanager
from io import BytesIO
from pathlib import Path
import hashlib
import warnings

import numpy as np
import simplejpeg
from PIL import Image, UnidentifiedImageError
from fastapi import FastAPI, File, UploadFile, HTTPException, Request
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

ROOT = Path(__file__).resolve().parent
MODEL = ROOT / 'models' / 'modelo.onnx'
SHA256 = '9059c1f64a4ce9477aa6180a2ff8fdbac2b0243bda220b189a955687e112317d'
CLASSES = ('glioma', 'meningioma', 'notumor', 'pituitary')
LABELS = ('Glioma', 'Meningioma', 'Sin tumor', 'Tumor hipofisario')
DISCLAIMER = 'Prototipo académico. No constituye un diagnóstico médico. No utilizar imágenes clínicas personales.'
MAX_BYTES = 8 * 1024 * 1024
MAX_PIXELS = 4096 * 4096
VERSION = '1.1.1'


def resize_bilinear(rgb):
    """Half-pixel bilinear resize, no antialias; matches tf.image.resize semantics."""
    h, w = rgb.shape[:2]
    y = np.clip((np.arange(128, dtype=np.float32)+0.5)*np.float32(h/128)-0.5, 0, h-1)
    x = np.clip((np.arange(128, dtype=np.float32)+0.5)*np.float32(w/128)-0.5, 0, w-1)
    y0, x0 = y.astype(np.intp), x.astype(np.intp)
    y1, x1 = np.minimum(y0+1,h-1), np.minimum(x0+1,w-1)
    wy, wx = (y-y0).astype(np.float32)[:,None,None], (x-x0).astype(np.float32)[None,:,None]
    a = rgb[y0[:,None],x0[None,:]].astype(np.float32)
    b = rgb[y0[:,None],x1[None,:]].astype(np.float32)
    c = rgb[y1[:,None],x0[None,:]].astype(np.float32)
    d = rgb[y1[:,None],x1[None,:]].astype(np.float32)
    top, bottom = a+(b-a)*wx, c+(d-c)*wx
    return np.ascontiguousarray((top+(bottom-top)*wy)[None,...],dtype=np.float32)


def preprocess(data):
    try:
        with warnings.catch_warnings():
            warnings.simplefilter('error', Image.DecompressionBombWarning)
            with Image.open(BytesIO(data)) as im:
                if im.format not in {'JPEG','PNG'}:
                    raise HTTPException(415, 'Solo imágenes JPEG o PNG.')
                if im.width*im.height > MAX_PIXELS:
                    raise HTTPException(413, 'Imagen demasiado grande en píxeles.')
                if getattr(im,'n_frames',1) != 1:
                    raise HTTPException(415, 'Solo imágenes estáticas.')
                if im.format == 'JPEG':
                    # TensorFlow decode_jpeg usa DCT rápida. Pillow difiere hasta
                    # varios niveles por píxel y cambia algunas predicciones.
                    rgb = simplejpeg.decode_jpeg(data, colorspace='RGB',
                                                 fastdct=True, fastupsample=False)
                else:
                    rgb = np.asarray(im.convert('RGB'))
    except HTTPException:
        raise
    except (Image.DecompressionBombError, Image.DecompressionBombWarning):
        raise HTTPException(413, 'Imagen demasiado grande.')
    except (UnidentifiedImageError, OSError, ValueError):
        raise HTTPException(422, 'Archivo de imagen inválido o corrupto.')
    return resize_bilinear(rgb)


def load_session():
    import onnxruntime as ort
    if hashlib.sha256(MODEL.read_bytes()).hexdigest() != SHA256:
        raise RuntimeError('El modelo no coincide con el FP32 aprobado.')
    opt = ort.SessionOptions()
    opt.intra_op_num_threads = 2
    opt.inter_op_num_threads = 1
    s = ort.InferenceSession(str(MODEL), sess_options=opt, providers=['CPUExecutionProvider'])
    inputs, outputs = s.get_inputs(), s.get_outputs()
    if len(inputs) != 1 or len(outputs) != 1:
        raise RuntimeError('Número de tensores ONNX inesperado.')
    inp, out = inputs[0], outputs[0]
    if (inp.name != 'images' or inp.type != 'tensor(float)' or inp.shape[1:] != [128,128,3]
            or out.name != 'Identity:0' or out.type != 'tensor(float)' or out.shape[1:] != [4]):
        raise RuntimeError('Contrato ONNX inesperado.')
    predict(s,np.zeros((1,128,128,3),dtype=np.float32))
    return s


def predict(session, x):
    raw = np.asarray(session.run(['Identity:0'], {'images':x})[0])
    if raw.shape != (1,4) or not np.isfinite(raw).all() or (raw < -1e-6).any() or (raw > 1+1e-6).any() or not np.isclose(raw.sum(),1,atol=1e-3):
        raise RuntimeError('Salida del modelo inválida.')
    scores = raw[0].tolist()
    i = int(np.argmax(raw[0]))
    return {'prediccion':CLASSES[i], 'etiqueta':LABELS[i], 'puntuacion_modelo':scores[i],
            'puntuaciones':dict(zip(CLASSES,scores)), 'modelo':'E7 ONNX FP32', 'version':VERSION,
            'advertencia':DISCLAIMER}


def create_app(session_factory=load_session):
    @asynccontextmanager
    async def lifespan(app):
        app.state.session = await run_in_threadpool(session_factory)
        yield
        app.state.session = None

    api = FastAPI(title='NeuroScan AI',version=VERSION,description=DISCLAIMER,lifespan=lifespan)

    api.mount('/static', StaticFiles(directory=ROOT / 'static'), name='static')

    @api.get('/', include_in_schema=False)
    def root():
        return FileResponse(ROOT / 'static' / 'index.html', headers={'Cache-Control':'no-cache'})

    @api.get('/favicon.ico', include_in_schema=False)
    def favicon():
        return FileResponse(ROOT / 'static' / 'favicon.svg', media_type='image/svg+xml')

    @api.get('/info')
    def info():
        return {'proyecto':'NeuroScan AI','documentacion':'/docs','advertencia':DISCLAIMER,'version':VERSION}

    @api.get('/health')
    def health(request: Request):
        if getattr(request.app.state,'session',None) is None:
            raise HTTPException(503,'Modelo no disponible.')
        return {'status':'ok','modelo':'E7 ONNX FP32','version':VERSION,'modelo_sha256':SHA256}

    @api.post('/predict')
    async def classify(request: Request, file: UploadFile = File(...,description='Imagen pública del dataset, JPEG o PNG; no datos de pacientes.')):
        try:
            data = await file.read(MAX_BYTES+1)
        finally:
            await file.close()
        if len(data)>MAX_BYTES:
            raise HTTPException(413,'Máximo 8 MB.')
        x = await run_in_threadpool(preprocess,data)
        try:
            return await run_in_threadpool(predict,request.app.state.session,x)
        except Exception:
            raise HTTPException(500,'No se pudo ejecutar la predicción.')
    return api

app = create_app()
