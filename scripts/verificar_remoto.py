"""Comprobar el contrato público con cuatro muestras y entradas inválidas."""
import argparse
import hashlib
import json
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from io import BytesIO
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]


def get(url):
    with urllib.request.urlopen(url, timeout=120) as response:
        return response.status, response.headers.get("Content-Type", ""), response.read()


def post(url, filename, image, content_type="image/jpeg"):
    boundary = "NeuroScanQA2026"
    header = (f'--{boundary}\r\nContent-Disposition: form-data; name="file"; '
              f'filename="{filename}"\r\nContent-Type: {content_type}\r\n\r\n').encode()
    body = header + image + f"\r\n--{boundary}--\r\n".encode()
    request = urllib.request.Request(url, data=body,
                                     headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
                                     method="POST")
    started = time.perf_counter()
    try:
        with urllib.request.urlopen(request, timeout=120) as response:
            status, payload = response.status, response.read()
    except urllib.error.HTTPError as error:
        status, payload = error.code, error.read()
    return status, json.loads(payload), round((time.perf_counter() - started) * 1000, 3)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", required=True)
    parser.add_argument("--output", type=Path, default=ROOT / "evidencias" / "qa_remoto.json")
    args = parser.parse_args()
    url = args.url.rstrip("/")
    baseline = json.loads((ROOT / "evidencias" / "validacion_dataset.json").read_text(encoding="utf-8"))
    health_status, _, health_bytes = get(url + "/health")
    docs_status, docs_type, docs_bytes = get(url + "/docs")
    result = {"timestamp_utc": datetime.now(timezone.utc).isoformat(), "url": url,
              "health": {"status": health_status, "body": json.loads(health_bytes)},
              "docs": {"status": docs_status, "content_type": docs_type,
                       "contains_swagger": b"swagger-ui" in docs_bytes.lower()},
              "examples": [], "invalid": []}
    passed = health_status == 200 and result["health"]["body"].get("status") == "ok"
    passed &= result["health"]["body"].get("modelo_sha256") == "9059c1f64a4ce9477aa6180a2ff8fdbac2b0243bda220b189a955687e112317d"
    passed &= docs_status == 200 and result["docs"]["contains_swagger"]
    for expected_class, case in baseline["demo"].items():
        image_path = ROOT / "evidencias" / "ejemplos" / Path(case["file"]).name
        image = image_path.read_bytes()
        status, response, elapsed = post(url + "/predict", image_path.name, image)
        baseline_scores = case["prediction"]["puntuaciones"]
        score_diff = max(abs(response.get("puntuaciones", {}).get(label, -1) - score)
                         for label, score in baseline_scores.items())
        valid = status == 200 and response.get("prediccion") == expected_class and score_diff < 1e-5
        result["examples"].append({"file": image_path.name, "sha256": hashlib.sha256(image).hexdigest(),
                                   "expected": expected_class, "status": status,
                                   "prediction": response.get("prediccion"),
                                   "max_score_diff": score_diff, "elapsed_ms": elapsed, "passed": valid})
        passed &= valid
    bmp_stream = BytesIO()
    with Image.open(ROOT / "evidencias" / "ejemplos" / "Te-gl_10.jpg") as sample:
        sample.save(bmp_stream, format="BMP")
    for name, filename, data, content_type, expected_status in [
        ("corrupto", "corrupt.jpg", b"not a JPEG", "image/jpeg", 422),
        ("formato", "bitmap.bmp", bmp_stream.getvalue(), "image/bmp", 415),
        ("demasiado_grande", "large.jpg", b"x" * (8 * 1024 * 1024 + 1), "image/jpeg", 413),
    ]:
        status, response, elapsed = post(url + "/predict", filename, data, content_type)
        valid = status == expected_status
        result["invalid"].append({"case": name, "expected_status": expected_status,
                                  "status": status, "body": response, "elapsed_ms": elapsed,
                                  "passed": valid})
        passed &= valid
    result["passed"] = bool(passed)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if not passed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
