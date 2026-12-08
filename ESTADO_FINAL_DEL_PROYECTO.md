# Estado final del proyecto — NeuroScan AI

**Corte:** 8 de diciembre de 2026. Prototipo académico; no usar para diagnóstico ni cargar imágenes de pacientes.

## Accesos

- Repositorio público: https://github.com/Gueremy/machin-learning-ev4
- Aplicación Render Free: https://neuroscan-ai-zvx1.onrender.com
- Salud: https://neuroscan-ai-zvx1.onrender.com/health
- Swagger: https://neuroscan-ai-zvx1.onrender.com/docs
- CI verificada: https://github.com/Gueremy/machin-learning-ev4/actions/runs/47990425443
- Presentación editable en ChatGPT Spaces: https://chatgpt.com/space/page_aa3d838bdd788191a7a36da3b3de6bc4

## Resultado entregado

- MobileNetV2 E7 exportado a ONNX FP32; archivo real `models/modelo.onnx`, SHA-256 `9059c1f64a4ce9477aa6180a2ff8fdbac2b0243bda220b189a955687e112317d`.
- Accuracy de prueba 92,1875 %, F1 macro 0,9198, 1.475/1.600 aciertos. Frente a Keras: 9,57 MB versus 23,70 MB y 11,88 ms versus 42,72 ms de inferencia media CPU. INT8 se descartó por accuracy 73,8125 % y recall de glioma 49,5 %.
- Paridad TensorFlow: 100 ejemplos con diferencia máxima 0; matriz de prueba ONNX idéntica a la referencia original. Hashes de 7.200 archivos públicos verificados.
- API FastAPI con `/health`, `/predict` y `/docs`; validación de SHA-256, modelo, tensor, formato, tamaño y archivo corrupto; interfaz responsiva con capturas de escritorio, tablet y móvil.
- 21 pruebas automatizadas aprobadas localmente y en GitHub Actions. El run 47990425443 sobre `d91e82a` concluyó con éxito.
- Render Free publicó automáticamente el commit `d91e82a58a28bdf44c9f96e24291ce76cbdc4ccb` como deploy `dep-dcbos6p5efls739ol7j0`, Live el 8 de diciembre a las 04:57:50 UTC. La QA remota posterior validó las cuatro clases, `/health`, `/docs` y códigos 422/415/413.
- Latencia HTTP: 30/30 solicitudes locales, media 19,93 ms y P95 33,37 ms; 30/30 remotas, media 316,61 ms y P95 398,17 ms. La primera solicitud fue separada; no se confirmó arranque en frío.

## Archivos de entrega

En `docs/entrega/` están el informe académico DOCX y PDF, y la presentación PPTX. El PPTX conserva las 12 diapositivas como imágenes completas por estabilidad visual; la versión editable original está en el enlace de Spaces. En la raíz están `RESULTADOS_DE_PRUEBAS.md` y `AUDITORIA_100_PUNTOS.md`. `docs/GUION_DEFENSA.md` distribuye la exposición de 9 minutos entre los tres integrantes y `docs/PREGUNTAS_Y_RESPUESTAS.md` contiene 32 preguntas con respuesta. Las cifras, CSV, JSON y capturas originales están en `evidencias/`.

## Pendientes honestos para la evaluación del 9 de diciembre

1. Volver a abrir `/health` y confirmar Render Live el **día de evaluación**. El plan Free puede suspenderse por inactividad; despertar el servicio antes de iniciar la demostración.
2. Ejecutar en vivo el flujo de carga de una imagen pública y mostrar `/predict` y Swagger.
3. Ensayar y realizar la defensa oral de 8 a 10 minutos. Cada integrante debe conocer el modelo, API, pruebas y despliegue.
4. Los tres integrantes deben revisar el informe, corregir atribuciones si procede y confirmar en su propia voz la sección de uso de IA.
5. La auditoría estima **89,5/100** con escala 100/50/0, porque las evidencias del día 9 y la defensa humana no se pueden acreditar anticipadamente. Es una estimación, no una nota oficial.

No se midió un verdadero arranque en frío ni se realizó validación clínica externa. La presencia de 33 tumores clasificados como «sin tumor» en el test exige no usar la aplicación para decisiones médicas.
