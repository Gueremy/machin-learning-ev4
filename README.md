# NeuroScan AI — Evaluación 4

Prototipo académico de clasificación de resonancias cerebrales públicas en cuatro clases (glioma, meningioma, sin tumor y tumor hipofisario). No constituye diagnóstico médico ni debe utilizarse con imágenes de pacientes.

## Estado de publicación
Repositorio inicializado en `main`. La aplicación completa está en el paquete local NeuroScan_Fases3_4_5.zip. **Hasta incorporar y verificar el archivo binario `models/modelo.onnx` y el resto de la aplicación, el repositorio no está listo para desplegarse.** No existe todavía una URL de Render verificada.

## Modelo seleccionado
E7 MobileNetV2 ONNX FP32. Benchmark de fase 2: accuracy de prueba 92,1875% (1475/1600), F1 macro 0,9198, tamaño 9,568301 MB, latencia de inferencia media en CPU 11,884 ms (no latencia HTTP). La cuantización INT8 fue descartada por pérdida de accuracy. 33 de 1200 imágenes con tumor se clasificaron como sin tumor; no hay validación clínica externa.

## Publicación prevista
Render Free, Python 3.11.9, rama `main`, FastAPI y ONNX Runtime, rutas `/`, `/docs`, `/health` y `/predict`. Pendientes: carga del paquete completo, validación de inferencia real, despliegue, benchmark HTTP externo y evidencia de publicación automática.

Dataset público: https://www.kaggle.com/datasets/masoudnickparvar/brain-tumor-mri-dataset
