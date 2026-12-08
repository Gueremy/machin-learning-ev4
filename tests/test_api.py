from io import BytesIO
from pathlib import Path
import numpy as np
import pytest
from PIL import Image
from fastapi.testclient import TestClient
from app import create_app, preprocess, resize_bilinear, SHA256, MODEL
import hashlib

class FakeSession:
    def run(self, outputs, inputs):
        assert outputs == ['Identity:0']
        x=inputs['images']
        assert x.shape==(1,128,128,3) and x.dtype==np.float32
        assert 0<=x.min()<=x.max()<=255
        return [np.array([[.1,.7,.1,.1]],dtype=np.float32)]

@pytest.fixture
def client():
    with TestClient(create_app(FakeSession)) as c:
        yield c

def img(fmt='PNG', mode='L'):
    b=BytesIO(); Image.new(mode,(17,31),123).save(b,format=fmt); return b.getvalue()

def test_health(client):
    health = client.get('/health').json()
    assert health['status']=='ok'
    assert health['modelo_sha256']==SHA256

def test_docs(client):
    assert client.get('/docs').status_code==200

def test_png(client):
    r=client.post('/predict',files={'file':('demo.png',img(),'image/png')})
    assert r.status_code==200 and r.json()['prediccion']=='meningioma'
    assert len(r.json()['puntuaciones'])==4 and 'diagnóstico' in r.json()['advertencia']

def test_jpeg(client):
    assert client.post('/predict',files={'file':('demo.jpg',img('JPEG'),'image/jpeg')}).status_code==200

def test_corrupt(client):
    assert client.post('/predict',files={'file':('fake.png',b'not image','image/png')}).status_code==422

def test_unsupported(client):
    assert client.post('/predict',files={'file':('fake.bmp',img('BMP'),'image/bmp')}).status_code==415

def test_missing(client):
    assert client.post('/predict').status_code==422

def test_size(client):
    assert client.post('/predict',files={'file':('big.png',b'x'*(8*1024*1024+1),'image/png')}).status_code==413

def test_no_normalization():
    x=preprocess(img()); assert x.shape==(1,128,128,3) and np.all(x==123)

def test_identity_resize():
    x=np.arange(128*128*3,dtype=np.uint8).reshape(128,128,3)
    assert np.array_equal(resize_bilinear(x)[0],x)

def test_model_hash():
    assert hashlib.sha256(MODEL.read_bytes()).hexdigest()==SHA256

def test_real_runtime():
    from app import app
    with TestClient(app) as c:
        assert c.get('/health').status_code==200
        r=c.post('/predict',files={'file':('synthetic.png',img(),'image/png')})
        assert r.status_code==200 and abs(sum(r.json()['puntuaciones'].values())-1)<.001

@pytest.mark.parametrize('name,expected', [
    ('Te-gl_10.jpg','glioma'),
    ('Te-aug-me_1.jpg','meningioma'),
    ('Te-no_1.jpg','notumor'),
    ('Te-pi_1.jpg','pituitary'),
])
def test_public_dataset_examples(name,expected):
    from app import app
    source=Path(__file__).resolve().parents[1]/'evidencias'/'ejemplos'/name
    with TestClient(app) as c:
        r=c.post('/predict',files={'file':(name,source.read_bytes(),'image/jpeg')})
        assert r.status_code==200
        assert r.json()['prediccion']==expected
        assert list(r.json()['puntuaciones'])==['glioma','meningioma','notumor','pituitary']

def test_frontend(client):
    r=client.get('/')
    assert r.status_code==200 and 'NeuroScan AI' in r.text and 'scan-form' in r.text
    assert 'no-cache' in r.headers['cache-control']

def test_static(client):
    assert client.get('/static/styles.css').status_code==200
    assert client.get('/favicon.ico').status_code==200
    assert client.get('/static/favicon.svg').status_code==200
    r=client.get('/static/app.js')
    assert r.status_code==200 and "fetch('/predict'" in r.text

def test_info(client):
    assert client.get('/info').json()['version']=='1.1.1'

def test_not_public_model(client):
    assert client.get('/models/modelo.onnx').status_code==404

def test_invalid_output():
    from app import predict
    class Invalid:
        def run(self,*args): return [np.array([[float('nan'),0,0,0]])]
    with pytest.raises(RuntimeError): predict(Invalid(),np.zeros((1,128,128,3),dtype=np.float32))
