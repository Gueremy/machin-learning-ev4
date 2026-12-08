# Auditoría de la pauta oficial — 18 indicadores, 100 puntos

**Corte:** 8 de diciembre de 2026. Fuente: `Evaluacion4_Enunciado_y_Escala_de_apreciacion_MachineLearning.pdf`, páginas 4–6. La escala oficial asigna 100 %, 50 % o 0 % por indicador. Este cálculo es una estimación documentada, no una calificación del docente. Estado «logrado» significa evidencia disponible hoy; «pendiente» indica una comprobación que requiere la evaluación o a los integrantes.

| Indicador | Requisito y evidencia concreta | Estado | Máximo | Estimado | Deficiencia / corrección aplicada |
|---|---|---|---:|---:|---|
| 1.1 | Problema, usuario y metas de velocidad/recursos; informe §1 y README con accuracy, tamaño y latencia. | Logrado | 5 | 5 | Se precisaron metas medibles. |
| 1.2 | Optimización comprobada: MobileNetV2 E7 → ONNX FP32 real, SHA-256 y pruebas de inferencia; `models/modelo.onnx`, `evidencias/paridad_tensorflow.json`. | Logrado | 8 | 8 | Se descartó INT8 por degradación medida. |
| 1.3 | Antes/después con tamaño, latencia y accuracy; `evidencias/comparacion.csv`, `benchmark_summary.csv`, figuras e informe tabla 1. | Logrado | 7 | 7 | Se separó inferencia pura de HTTP. |
| 1.4 | Elección de nube con velocidad, memoria observada, costo Free y privacidad; informe §2, §6, `DESPLIEGUE.md`. | Logrado | 5 | 5 | Se acotó que la memoria observada no es un máximo garantizado. |
| 2.1 | Fases ordenadas de modelo a seguimiento; informe §4. | Logrado | 6 | 6 | Plan incluye optimización, empaquetado, publicación, pruebas y monitoreo. |
| 2.2 | Responsables, entregables y tiempos por fase; tabla del informe §4. | Logrado | 5 | 5 | Los integrantes deben confirmar su atribución personal antes de entregar. |
| 2.3 | Al menos tres riesgos con contingencia; tabla del informe §4. | Logrado | 5 | 5 | Incluye suspensión Free, desajuste de preprocesamiento y falsos `notumor`. |
| 2.4 | Criterios de éxito medibles y verificados; informe §4 y §7. | Logrado | 4 | 4 | Disponibilidad exige nueva comprobación el día de evaluación. |
| 3.1 | Explicación de CI aplicada al modelo, pruebas, versionado y publicación; informe §5, `.github/workflows/ci.yml`, ejecución GitHub Actions 47990425443. | Logrado | 6 | 6 | 21 pruebas aprobadas en Python 3.11, 0 fallidas; repetir el control tras el push final. |
| 3.2 | Commit en `main` provoca publicación automática; commit `d91e82a`, deploy `dep-dcbos6p5efls739ol7j0`, `evidencias/render_despliegue_automatico.json`. | Logrado | 6 | 6 | Trigger `new_commit` y estado Live verificados. |
| 3.3 | Controles futuros y propósito; informe §5: pruebas de paridad/accuracy como gate y smoke test de `/health` después de publicar. | Logrado | 3 | 3 | Se añadieron pruebas automáticas del repositorio. |
| 4.1 | Repositorio público `main` con app, requirements, modelo y README; GitHub y árbol del proyecto. | Logrado | 5 | 5 | El modelo ONNX real se publicó, no placeholder. |
| 4.2 | Render Live y `/health` 200 el día de evaluación; URL pública y JSON de QA actual. | **Pendiente de reconfirmar** | 6 | 3 | La pauta exige comprobarlo **el día de evaluación**; repetir `scripts/verificar_remoto.py` el 9 de diciembre y guardar captura. |
| 4.3 | `/predict` con preprocesamiento del entrenamiento y respuesta coherente; 1.600 predicciones reproducidas, cuatro ejemplos públicos y QA remoto. | Logrado | 9 | 9 | Se corrigió la paridad JPEG y se evitó doble normalización. |
| 4.4 | Ejemplos reales comprensibles para usuario no técnico; frontend, cuatro clases, capturas escritorio/tablet/móvil y advertencias. | Logrado | 6 | 6 | La demo oral aún debe ejecutarse; la interfaz y capturas ya están listas. |
| 4.5 | Latencia desde cliente externo con repeticiones y comparación local; `evidencias/http_local.csv/json`, `http_remoto.csv/json`, figura HTTP. | Logrado | 4 | 4 | 30/30 solicitudes válidas en cada entorno. El arranque en frío no se afirmó como medido. |
| 5.1 | Demostración oral en vivo, 8–10 min y defensa individual; `docs/GUION_DEFENSA.md`, presentación y guía. | **Pendiente de la defensa** | 5 | 0 | No puede demostrarse por adelantado; los tres deben ensayar y responder. |
| 5.2 | Informe ordenado y bibliografía; PDF/DOCX §1–8 y declaración específica de Codex en §8. | **Parcial** | 5 | 2,5 | Falta revisión y confirmación personal de los integrantes; el informe declara esa verificación pendiente sin inventarla. |
| **Total** | | | **100** | **89,5** | **Potencial restante: 10,5 puntos que dependen de comprobaciones y defensa humana.** |

## Comprobaciones adicionales solicitadas por el equipo

- **Fase 3:** 21 pruebas locales aprobadas, cero omitidas; paridad TensorFlow en 100 muestras y matriz idéntica en 1.600.
- **Fase 4:** capturas reales a 1.280, 768 y 390 píxeles CSS; captura real de predicción y Swagger.
- **Fase 5:** Render Free, Python 3.11.9, `main`, auto deploy, `/health`, ONNX Runtime CPU, un worker.
- **Fase 6:** 30 repeticiones HTTP locales y remotas. La primera solicitud se guardó aparte, sin prueba suficiente para etiquetarla como arranque en frío. Este requisito adicional del equipo no aparece como indicador independiente de la escala oficial.
- **Fase 7:** se conservan hashes, horarios y trigger del despliegue automático. GitHub Actions completó 21 pruebas; el indicador 3.2 se apoya en el deploy observado.

## Acciones para el día 9 de diciembre

1. Abrir `https://neuroscan-ai-zvx1.onrender.com/health` y verificar `status: ok`, versión y SHA-256; guardar captura de Render Live.
2. Enviar una imagen pública de las cuatro clases a `/predict`, comprobar el resultado y demostrar la interfaz.
3. Ensayar la exposición completa de 8–10 minutos con cronómetro. Cada integrante responde preguntas sobre las tres partes.
4. Los integrantes revisan el informe y confirman la sección de uso de IA en sus propias palabras.
5. Entregar PDF, DOCX, PPTX, ZIP y enlaces. Si el servicio está dormido, abrirlo con anticipación y esperar el despertar.
