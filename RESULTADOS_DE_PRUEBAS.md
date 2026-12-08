# Resultados de pruebas — NeuroScan AI

**Corte:** 8 de diciembre de 2026. Las cifras de inferencia pura provienen de los archivos originales de fase 2; las cifras HTTP y las comprobaciones de la API proceden de pruebas reproducidas en esta entrega.

| Comprobación | Resultado | Evidencia |
|---|---:|---|
| Pruebas automatizadas locales | 21 aprobadas, 0 fallidas, 0 omitidas | `evidencias/tests_final.txt` |
| GitHub Actions sobre `d91e82a` | 21 aprobadas, ejecución exitosa | `evidencias/github_actions_ci.json` y [run 47990425443](https://github.com/Gueremy/machin-learning-ev4/actions/runs/47990425443) |
| Dataset público | 7.200/7.200 hashes SHA-256 coincidentes | `evidencias/validacion_dataset.json` y manifiesto |
| Paridad de píxeles y puntuaciones con TensorFlow | Diferencia máxima 0 en 100 muestras | `evidencias/paridad_tensorflow.json` |
| ONNX FP32 en test | 1.475/1.600 correctas, accuracy 92,1875 %; misma matriz de confusión | `evidencias/validacion_dataset.json`, `evidencias/predicciones_test.csv` |
| Inferencia remota después del deploy | 4/4 clases y puntuaciones idénticas a la referencia | `evidencias/qa_remoto_final.json` |
| Entradas inválidas remotas | corrupta 422, formato 415, >8 MiB 413 | `evidencias/qa_remoto_final.json` |
| GET `/health`, GET `/docs` | HTTP 200, modelo y Swagger cargados | `evidencias/qa_remoto_final.json` |
| HTTP local, 30 solicitudes | 30/30; media 19,93 ms; P95 33,37 ms | `evidencias/http_local.csv/json` |
| HTTP Render externo, 30 solicitudes | 30/30; media 316,61 ms; P95 398,17 ms | `evidencias/http_remoto.csv/json` |
| Despliegue automático | `new_commit`, Live en Render Free | `evidencias/render_despliegue_automatico.json` y panel Render |

La matriz de confusión FP32, con filas reales y columnas predichas en orden glioma, meningioma, notumor, pituitary, es `[[304,64,25,7],[9,375,8,8],[0,0,400,0],[1,3,0,396]]`. De las imágenes con tumor, 33 se predijeron como «sin tumor». No hay validación clínica externa.

La primera solicitud HTTP se registró por separado y se excluyó de los 30 valores resumidos. No se confirmó una suspensión previa de 15 minutos; por ello no se presenta como medición de arranque en frío.

La advertencia local/CI proviene de la interfaz de pruebas FastAPI/Starlette con `httpx` y no produjo fallas. La revisión posterior del workflow actualiza las versiones de `actions/checkout` y `actions/setup-python` para eliminar la anotación sobre Node 20; su ejecución se comprueba por separado.
