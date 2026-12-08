# Guion de exposición — NeuroScan AI

Duración objetivo: 9 minutos. La distribución propuesta es una preparación; cada integrante debe ensayar y poder explicar también los segmentos de los demás. Usar únicamente imágenes públicas de `evidencias/ejemplos/` en la demostración. Abrir la URL pública con antelación por la suspensión posible del plan Free.

| Tiempo | Diapositivas | Expositor propuesto | Acción |
|---|---|---|---|
| 0:00–2:45 | 1–3 | Gueremy | Problema, necesidad, dataset y metas. |
| 2:45–5:35 | 4–7 | Sebastián | MobileNetV2 E7, ONNX FP32, comparación y contrato de inferencia. |
| 5:35–8:35 | 8–11 | Bastian | Render, integración y despliegue continuos, demostración y límites. |
| 8:35–9:00 | 12 | Los tres | Conclusión y transición a preguntas. |

## Gueremy — problema y datos (0:00–2:45)

**0:00–0:30, diapositiva 1.** “NeuroScan AI es un prototipo académico que clasifica imágenes públicas de resonancia cerebral en glioma, meningioma, sin tumor y tumor hipofisario. No diagnostica ni debe recibir estudios de pacientes. Presentaremos el modelo, su implementación y una prueba real en internet”.

**0:30–1:25, diapositiva 2.** “La necesidad de la evaluación era convertir un modelo entrenado en una aplicación verificable y rápida. Un usuario no técnico puede cargar una muestra pública, ver las cuatro puntuaciones y entender los límites. Fijamos como metas conservar al menos 92 % de accuracy en el test original, reducir tamaño y latencia de inferencia, y mantener el servicio disponible en Render el día de la evaluación. La disponibilidad debe verificarse de nuevo ese día”.

**1:25–2:45, diapositiva 3.** “El dataset público tiene 7.200 imágenes: 5.600 de entrenamiento y 1.600 de prueba, con 1.400 y 400 por clase, respectivamente. Contrastamos los hashes de todos los archivos con el manifiesto de la fase 2. El test se mantuvo reservado para la evaluación final. No es una muestra clínica externa y su equilibrio por clase no representa necesariamente la población real”. Transición: “Sebastián explicará qué versión del modelo elegimos y por qué”.

## Sebastián — modelo y API (2:45–5:35)

**2:45–3:30, diapositiva 4.** “Partimos de MobileNetV2 E7, ya entrenado en las fases previas; no volvimos a entrenarlo. Exportamos a ONNX FP32 y verificamos la huella SHA-256 del archivo real. El tensor de entrada es `float32`, RGB, `1×128×128×3`, con valores de 0 a 255. La normalización a −1..1 ya está incorporada en el grafo; aplicarla otra vez dañaría la predicción”.

**3:30–4:25, diapositiva 5.** “El modelo Keras y FP32 obtienen ambos 92,1875 % de accuracy y F1 macro 0,9198 en 1.600 imágenes. FP32 baja de 23,70 a 9,57 MB y de 42,72 a 11,88 ms de inferencia media CPU: 59,62 % menos tamaño y 3,59 veces la velocidad. INT8 ocupa 2,85 MB, pero cae a 73,8125 % de accuracy; por eso no lo desplegamos. Son mediciones de inferencia pura, distintas de HTTP”.

**4:25–5:05, diapositiva 6.** “La matriz FP32 reproduce exactamente el resultado original. Sin embargo, 33 imágenes con tumor se predijeron como sin tumor, entre ellas 25 gliomas. El recall de glioma es 76 %. La salida `notumor` nunca permite descartar enfermedad”.

**5:05–5:35, diapositiva 7.** “FastAPI valida formato y tamaño, decodifica y redimensiona con el mismo preprocesamiento de TensorFlow y ejecuta ONNX Runtime CPU. Comparamos las 1.600 predicciones con la matriz original y 100 muestras a nivel de píxel y puntuación. La API ofrece `/health`, `/predict` y Swagger en `/docs`”. Transición: “Bastian mostrará cómo se publica y usa”.

## Bastian — despliegue, demo y límites (5:35–8:35)

**5:35–6:15, diapositiva 8.** “La aplicación pública está en Render Free, Python 3.11.9, un worker y ONNX Runtime CPU. El servicio comprueba el SHA-256 del modelo al iniciar y `/health` informa la versión y la huella. Render detectó un commit en `main` y publicó automáticamente la versión 1.1.1. CI son las pruebas automáticas del cambio; despliegue continuo es llevar el commit al servicio. También agregamos GitHub Actions para ejecutar pytest en cada push y pull request”.

**6:15–7:25, diapositivas 9–10.** “Abrimos la aplicación, comprobamos el estado de la API, seleccionamos `Te-gl_10.jpg` de los ejemplos públicos, marcamos su procedencia y pulsamos Analizar. Vemos glioma y las cuatro puntuaciones, además del tiempo HTTP que mide el navegador. Limpiamos el resultado y abrimos Swagger. Si Render estaba dormido, esperamos el primer despertar y explicamos que no corresponde a la latencia estable”. URL: `https://neuroscan-ai-zvx1.onrender.com`.

**7:25–8:10, diapositiva 11.** “Treinta solicitudes válidas desde un cliente externo dieron media 316,61 ms y P95 398,17 ms; en local, 19,93 y 33,37 ms. La diferencia incluye red, TLS, servicio y servidor. La primera petición registrada no se ha demostrado como arranque en frío y se reporta por separado. El modelo no está calibrado clínicamente; el dataset puede no generalizar a otros centros y no se almacenan historiales”.

**8:10–8:35, diapositiva 11.** “Si falla internet, usamos capturas y logs, pero según la pauta eso puede limitar la nota de servicio y `/predict` al 50 %. La prioridad es mostrar la URL Live y una predicción real”.

## Cierre conjunto (8:35–9:00)

**Diapositiva 12.** Gueremy: “Conservamos la exactitud al optimizar”. Sebastián: “Verificamos la equivalencia del preprocesamiento y del modelo”. Bastian: “La aplicación funciona en Render con pruebas y evidencia”. Los tres: “Es una demostración de ingeniería, no una herramienta clínica. Quedamos atentos a preguntas”.

## Ensayo cruzado obligatorio

- Cada integrante debe explicar sin notas el orden de clases, el tensor y la normalización interna.
- Cada integrante debe distinguir inferencia pura de latencia HTTP y explicar por qué se descartó INT8.
- Cada integrante debe mostrar `/health`, `/predict`, la matriz de confusión y el commit de despliegue.
- Cada integrante debe poder mencionar los 33 falsos `notumor`, el recall de glioma y la ausencia de validación clínica.
- Antes de la defensa, cada integrante ensaya una ronda de preguntas de un segmento ajeno al suyo y verifica la URL Live el mismo día.
