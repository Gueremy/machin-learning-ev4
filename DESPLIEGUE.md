# Publicación en Render Free

Repositorio autorizado: https://github.com/Gueremy/machin-learning-ev4, rama `main`.

## Configuración

| Campo | Valor |
|---|---|
| Tipo | Web Service |
| Plan | Free |
| Runtime | Python |
| Rama | main |
| Build | `pip install -r requirements.txt` |
| Start | `uvicorn app:app --host 0.0.0.0 --port $PORT --workers 1` |
| Variable | `PYTHON_VERSION=3.11.9` |
| Health check | `/health` |
| Auto deploy | cada commit en main |

El archivo `render.yaml` expresa esta configuración. El modelo ONNX real se carga al arrancar y su SHA-256 se compara con el valor esperado. Si falta el binario o no cumple el contrato, el servicio debe fallar en lugar de aparentar estar sano. El plan Free puede dormir después de 15 minutos de inactividad; abrir el servicio antes de una demostración.

## Verificación posterior a cada publicación

1. Comprobar estado `Live` y que `/health` responde `status: ok`.
2. Abrir `/docs` y enviar una muestra pública a `/predict`.
3. Abrir `/` en escritorio y móvil, probar selección, arrastre, barra de resultados y limpieza.
4. Registrar hash de commit, hora y logs de despliegue en `evidencias/`.
5. Medir 30 solicitudes HTTP desde un cliente distinto del servidor con `scripts/benchmark_http.py` y guardar CSV y JSON. Medir el primer despertar por separado solo después de confirmar 15 minutos de inactividad.

No se usan TensorFlow ni PyTorch en producción. No se deben subir contraseñas, archivos `.env`, claves o imágenes clínicas privadas.
