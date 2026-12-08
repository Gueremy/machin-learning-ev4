# NeuroScan AI — Evaluación Sumativa 4

Prototipo académico de clasificación de resonancias cerebrales públicas en cuatro clases: **glioma**, **meningioma**, **notumor** y **pituitary**. La interfaz permite subir una imagen, ver las cuatro puntuaciones y consultar la API. **No es una herramienta de diagnóstico; no cargue imágenes de pacientes ni datos personales.**

Repositorio: https://github.com/Gueremy/machin-learning-ev4

[![Pruebas NeuroScan](https://github.com/Gueremy/machin-learning-ev4/actions/workflows/ci.yml/badge.svg)](https://github.com/Gueremy/machin-learning-ev4/actions/workflows/ci.yml) · [Aplicación pública](https://neuroscan-ai-zvx1.onrender.com) · [Swagger](https://neuroscan-ai-zvx1.onrender.com/docs)

## Resultado comprobado

Se exportó MobileNetV2 E7 de Keras a ONNX FP32 sin volver a entrenar. El modelo real está en `models/modelo.onnx` (SHA-256 `9059c1f64a4ce9477aa6180a2ff8fdbac2b0243bda220b189a955687e112317d`). La elección se hizo con validación antes de consultar el conjunto de prueba. INT8 se descartó por pérdida de calidad.

| Modelo | Accuracy de prueba | F1 macro | Tamaño MB decimales | Inferencia media CPU | Recall glioma | Tumores predichos sin tumor |
|---|---:|---:|---:|---:|---:|---:|
| Keras E7 | 92,1875 % | 0,9198 | 23,70 | 42,72 ms | 76 % | 33 |
| ONNX FP32 | 92,1875 % | 0,9198 | 9,57 | 11,88 ms | 76 % | 33 |
| ONNX INT8 | 73,8125 % | 0,7332 | 2,85 | 16,36 ms | 49,5 % | 244 |

El benchmark de inferencia original usó CPU, dos hilos, 15 calentamientos y 100 repeticiones. **No representa la latencia HTTP.** FP32 reduce el tamaño 59,62 % y la latencia media de inferencia 3,59 veces frente a Keras. Los CSV y matrices originales están en `evidencias/`.

Se descargó el dataset público [Brain Tumor MRI Dataset](https://www.kaggle.com/datasets/masoudnickparvar/brain-tumor-mri-dataset) y se verificaron los SHA-256 de sus 7.200 archivos contra el manifiesto de fase 2. La API reprodujo exactamente la matriz de prueba original en sus 1.600 imágenes: `[[304,64,25,7],[9,375,8,8],[0,0,400,0],[1,3,0,396]]`, filas reales y columnas predichas en el orden de clases indicado. Las 100 imágenes de la comprobación TensorFlow tuvieron diferencia máxima de píxeles y puntuaciones igual a cero. Estos resultados describen solo el dataset evaluado.

## Ejecutar localmente

Requiere Python 3.11.9 (o una versión compatible) y memoria suficiente para ONNX Runtime.

```bash
python -m venv .venv
# Activar .venv según el sistema operativo.
pip install -r requirements-dev.txt
python -m pytest -q
uvicorn app:app --host 127.0.0.1 --port 8000 --workers 1
```

Abra `http://127.0.0.1:8000/` para usar la interfaz o `/docs` para Swagger. `GET /health` devuelve `status: ok` cuando el modelo está cargado. `POST /predict` recibe `multipart/form-data`, campo `file`, imagen JPEG o PNG de máximo 8 MiB y 16.777.216 píxeles. Ejemplo:

```bash
curl -F "file=@evidencias/ejemplos/Te-gl_10.jpg" http://127.0.0.1:8000/predict
```

La respuesta incluye `prediccion`, `etiqueta`, `puntuacion_modelo`, `puntuaciones` (cuatro valores softmax que suman 1), `modelo`, `version` y `advertencia`. Las puntuaciones no están calibradas como probabilidades clínicas.

## Contrato del modelo

La entrada es un único tensor `images`, `float32`, NHWC, `1 × 128 × 128 × 3`, RGB, valores de 0 a 255. La imagen se decodifica y redimensiona con interpolación bilineal de coordenadas half-pixel. En JPEG se utiliza DCT rápida para igualar la decodificación de TensorFlow. La normalización `x / 127,5 - 1` está **dentro del modelo**: la API no la repite. La salida `Identity:0` contiene cuatro puntuaciones en este orden: `glioma`, `meningioma`, `notumor`, `pituitary`.

El servidor verifica el SHA-256, nombres, tipos y dimensiones de los tensores al arrancar. Rechaza archivos demasiado grandes, corruptos o de formato inválido. No guarda imágenes ni historiales; el procesamiento multipart puede usar almacenamiento temporal efímero. La interfaz solicita confirmar que el ejemplo es público.

## Pruebas y mediciones

```bash
python -m pytest -q
python scripts/benchmark_local.py
python scripts/benchmark_http.py --url https://URL-DEL-SERVICIO --image evidencias/ejemplos/Te-gl_10.jpg --output evidencias/http_remoto
# Solo en un entorno de desarrollo que tenga TensorFlow:
python scripts/verificar_paridad.py RUTA_AL_ZIP_DEL_DATASET
```

`benchmark_http.py` registra 30 solicitudes HTTP válidas como mínimo en CSV y resume media, mediana, mínimo, máximo, P95 y éxito en JSON. La primera solicitud se conserva aparte; no se etiqueta como arranque en frío sin demostrar 15 minutos de inactividad. La medición local usa Uvicorn en un puerto efímero. `scripts/verificar_remoto.py --url URL` comprueba `/health`, Swagger, cuatro imágenes públicas y tres errores HTTP; además compara las puntuaciones con la referencia local. El dataset completo no se publica en el repositorio; `evidencias/ejemplos/` contiene cuatro imágenes públicas con su procedencia en `validacion_dataset.json`.

## Despliegue

`render.yaml` propone Web Service Free, rama `main`, Python 3.11.9, un worker, `pip install -r requirements.txt`, `uvicorn app:app --host 0.0.0.0 --port $PORT --workers 1`, comprobación `/health` y despliegue automático. El endpoint `/health` informa la versión y el SHA-256 del modelo verificado al arrancar. Producción usa ONNX Runtime CPU y no instala TensorFlow ni PyTorch. El plan Free se suspende tras inactividad; conviene abrir la URL antes de la demostración. Consulte `DESPLIEGUE.md` y el estado final en `ESTADO_FINAL_DEL_PROYECTO.md`.

## Límites

El conjunto de prueba contiene 400 imágenes por clase, pero no aporta validación clínica externa. En la matriz de prueba, 33 imágenes con tumor fueron etiquetadas como `notumor`, incluidas 25 con glioma. La clase `notumor` no excluye enfermedad. Es posible que imágenes de otros centros, protocolos, escáneres o poblaciones se comporten distinto. No usar este software para decisiones médicas.

## Estructura

`app.py` implementa FastAPI; `static/` contiene la interfaz sin dependencias de frontend; `models/` el binario real; `tests/` las pruebas automatizadas; `scripts/` la reproducción de paridad y benchmark; `evidencias/` métricas, predicciones y muestras; `notebooks/` conserva fases 1, 2 y el trabajo previo; `docs/` contiene materiales académicos.

Para la entrega y defensa, consulte `ESTADO_FINAL_DEL_PROYECTO.md`, `AUDITORIA_100_PUNTOS.md`, `RESULTADOS_DE_PRUEBAS.md`, `docs/GUION_DEFENSA.md` y `docs/PREGUNTAS_Y_RESPUESTAS.md`. Los archivos DOCX, PDF y PPTX se incluyen en `docs/entrega/`.
