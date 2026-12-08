"""Comparar el preprocesamiento de la API con TensorFlow (solo desarrollo).

Uso: python scripts/verificar_paridad.py dataset.zip
TensorFlow no forma parte de las dependencias de producción.
"""
import argparse
import json
import sys
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import tensorflow as tf

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from app import CLASSES, load_session, preprocess


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset_zip", type=Path)
    parser.add_argument("--output", type=Path, default=ROOT / "evidencias/paridad_tensorflow.json")
    args = parser.parse_args()
    session = load_session()
    n = 0
    max_pixel_diff = 0.0
    max_score_diff = 0.0
    disagreements = []
    with ZipFile(args.dataset_zip) as archive:
        for cls in CLASSES:
            names = sorted(name for name in archive.namelist() if name.startswith(f"Testing/{cls}/"))[:25]
            if len(names) != 25:
                raise RuntimeError(f"Se esperaban 25 imágenes de {cls}")
            for name in names:
                raw = archive.read(name)
                reference = tf.image.resize(
                    tf.io.decode_image(raw, channels=3, expand_animations=False),
                    [128, 128], method="bilinear"
                ).numpy()[None, ...]
                actual = preprocess(raw)
                max_pixel_diff = max(max_pixel_diff, float(np.max(np.abs(reference - actual))))
                a, b = [session.run(["Identity:0"], {"images": x})[0] for x in (reference, actual)]
                max_score_diff = max(max_score_diff, float(np.max(np.abs(a - b))))
                if int(np.argmax(a)) != int(np.argmax(b)):
                    disagreements.append(name)
                n += 1
    result = {
        "muestras": n,
        "muestras_por_clase": 25,
        "tensorflow": tf.__version__,
        "max_diferencia_pixel": max_pixel_diff,
        "max_diferencia_puntuacion": max_score_diff,
        "coincidencia_clase": (n - len(disagreements)) / n,
        "desacuerdos": disagreements,
        "metodo": "tf.io.decode_image RGB + tf.image.resize bilinear frente a preprocess de FastAPI",
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if max_pixel_diff != 0 or max_score_diff != 0 or disagreements:
        raise SystemExit("Paridad no exacta")


if __name__ == "__main__":
    main()
