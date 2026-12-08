# Guía de defensa — 32 preguntas probables

Las respuestas usan evidencias del repositorio. Son apoyo para estudiar, no un texto para leer sin comprobar la aplicación el día de la evaluación.

1. **¿Qué problema resuelve?** Convierte un clasificador académico de resonancias públicas en una aplicación verificable por usuarios no técnicos. No resuelve diagnóstico clínico.
2. **¿Quién usaría el prototipo?** Estudiantes y docentes para explorar un flujo de inferencia y despliegue. No pacientes ni profesionales para decisiones de atención.
3. **¿Cuántas clases hay y en qué orden?** `glioma`, `meningioma`, `notumor`, `pituitary`. El orden es parte del contrato de la salida.
4. **¿Cuál es el dataset?** Brain Tumor MRI Dataset público de Kaggle, con 5.600 imágenes de entrenamiento y 1.600 de prueba; 1.400 y 400 por clase.
5. **¿Cómo evitaron cambiar el test?** Se cotejaron nombres y SHA-256 de los 7.200 archivos con el manifiesto de fase 2; el test original se usó para evaluación, no para reentrenar.
6. **¿Por qué MobileNetV2?** Es la arquitectura de la fase previa. Usa convoluciones separables y bloques residuales invertidos; aquí se heredó el modelo E7 y se optimizó su representación para servirlo.
7. **¿Volvieron a entrenar el modelo?** No. El objetivo fue verificar y desplegar E7, cuya calidad ya estaba medida.
8. **¿Qué es ONNX?** Un formato interoperable de grafos de inferencia. Permitió ejecutar el modelo con ONNX Runtime CPU en el servidor.
9. **¿Qué significa FP32?** Los pesos y operaciones se conservan en punto flotante de 32 bits en esta exportación.
10. **¿Qué optimización aplicaron?** Exportación a ONNX FP32. El binario bajó de 23,70 a 9,57 MB y la media CPU de 42,72 a 11,88 ms en el benchmark de inferencia.
11. **¿Por qué descartaron INT8?** Su accuracy cayó a 73,8125 %, el recall de glioma a 49,5 % y los tumores predichos como `notumor` subieron de 33 a 244.
12. **¿Qué calidad mantuvo FP32?** Accuracy 92,1875 % y F1 macro 0,9198 en las 1.600 imágenes del test original, iguales a Keras E7.
13. **¿Es 92,19 % precisión clínica?** No. Es accuracy en un dataset público concreto, sin evaluación clínica externa.
14. **¿Cuál es el principal error?** En el test, 33 imágenes con tumor fueron etiquetadas `notumor`; 25 eran gliomas. Por eso el resultado no puede descartar enfermedad.
15. **¿Qué indica la matriz de confusión?** Cada fila es una clase real y cada columna una predicción. La diagonal muestra aciertos; fuera de ella aparecen confusiones, como glioma→`notumor`.
16. **¿Qué forma tiene la entrada?** Un tensor `float32` RGB, NHWC, `1×128×128×3`, con valores de píxel 0..255.
17. **¿Dónde está la normalización?** Dentro del modelo exportado: `x/127,5−1`. La API no debe aplicarla otra vez.
18. **¿Cómo igualaron el preprocesamiento?** Reprodujeron decodificación JPEG y redimensión bilineal de TensorFlow. En 100 muestras la diferencia máxima de píxeles y puntuaciones fue cero; en las 1.600 se reprodujo exactamente la matriz.
19. **¿Qué verifica el SHA-256?** Que el archivo ONNX desplegado coincide byte a byte con el binario aprobado. `/health` publica la huella verificada al arranque.
20. **¿Qué hace `/predict`?** Recibe una imagen JPEG o PNG pública como `multipart/form-data`, valida tamaño y formato, ejecuta ONNX y devuelve clase, cuatro puntuaciones, versión y advertencia.
21. **¿Qué ocurre con un archivo corrupto o enorme?** La API responde con error HTTP documentado: 422 para imagen ilegible, 415 para formato no admitido y 413 para tamaño excesivo.
22. **¿Qué hace `/health`?** Confirma que el proceso cargó el modelo y muestra `status: ok`, versión y SHA-256; permite una comprobación de disponibilidad.
23. **¿Para qué sirve `/docs`?** Swagger muestra el contrato OpenAPI y permite inspeccionar y ensayar los endpoints.
24. **¿Qué pruebas automatizadas pasaron?** 21 pruebas locales, cero fallidas y cero omitidas; incluyen inferencia ONNX real, validaciones, frontend y contrato HTTP.
25. **¿Qué es integración continua aquí?** Cada cambio en `main` se versiona y GitHub Actions ejecuta pytest. Es un control automático antes o durante la publicación.
26. **¿Y despliegue continuo?** Render detecta un nuevo commit de `main`, reconstruye el servicio y publica una nueva versión. El deploy `new_commit` de la versión 1.1.1 quedó Live.
27. **¿Qué mejora agregarían a CI?** Comparar métricas de un subconjunto fijado y la huella del modelo antes de publicar; una regresión bloquearía el cambio. También ejecutar smoke tests remotos tras el deploy.
28. **¿Por qué nube y Render Free?** Permite acceso público y comprobación por el docente sin instalar el modelo en su equipo. El modelo de 9,57 MB y memoria observada cercana a 100–152 MB caben en el plan Free; la contrapartida es suspensión por inactividad.
29. **¿Qué diferencia hay entre inferencia y HTTP?** Inferencia mide solo ejecución del modelo en CPU. HTTP incluye envío, red, TLS, validación, decodificación y respuesta. Las medias observadas fueron 11,88 ms de inferencia y 316,61 ms HTTP remoto.
30. **¿Cómo midieron HTTP remoto?** Treinta solicitudes válidas desde un cliente independiente; CSV/JSON guardan media 316,61 ms, mediana 301,15, mínimo 292,29, máximo 525,21, P95 398,17 y éxito 30/30. Se comparó con 30 solicitudes locales.
31. **¿Midieron arranque en frío?** Registramos la primera solicitud aparte, pero no demostramos inactividad previa de 15 minutos ni una suspensión. Por tanto no la presentamos como medida confirmada de arranque en frío.
32. **¿Qué límites éticos y técnicos tiene?** No usa datos clínicos privados ni guarda historiales, las puntuaciones no están calibradas, hay falsos negativos y falta validación por centro, escáner y población. La interfaz advierte uso académico.

## Datos de bolsillo

| Dato | Valor |
|---|---:|
| Test | 1.600 imágenes, 400 por clase |
| Accuracy / F1 macro FP32 | 92,1875 % / 0,9198 |
| Tamaño Keras → FP32 → INT8 | 23,70 → 9,57 → 2,85 MB |
| Inferencia media CPU | 42,72 → 11,88 → 16,36 ms |
| HTTP local / remoto, 30 repeticiones | 19,93 / 316,61 ms media |
| HTTP remoto P95 | 398,17 ms |
| Tumores predichos `notumor` FP32 | 33 |
| Pruebas automatizadas locales | 21 aprobadas, 0 omitidas |
| Modelo SHA-256 | `9059c1f64a4ce9477aa6180a2ff8fdbac2b0243bda220b189a955687e112317d` |

Repositorio: https://github.com/Gueremy/machin-learning-ev4

Aplicación: https://neuroscan-ai-zvx1.onrender.com

Swagger: https://neuroscan-ai-zvx1.onrender.com/docs
