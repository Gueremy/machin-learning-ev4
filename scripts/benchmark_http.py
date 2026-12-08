"""Medir la latencia HTTP completa desde un cliente independiente del servidor.

Ejemplo: python scripts/benchmark_http.py --url http://127.0.0.1:8000 \
  --image evidencias/ejemplos/Te-gl_10.jpg --output evidencias/http_local
"""
import argparse
import csv
import json
import statistics
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path


def percentile(values, p):
    ordered = sorted(values)
    pos = (len(ordered) - 1) * p / 100
    low = int(pos)
    high = min(low + 1, len(ordered) - 1)
    return ordered[low] + (ordered[high] - ordered[low]) * (pos - low)


def request(url, body, boundary, timeout):
    req = urllib.request.Request(
        url.rstrip("/") + "/predict",
        data=body,
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
        method="POST",
    )
    start = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as response:
            payload = response.read()
            code = response.status
        data = json.loads(payload)
        prediction = data.get("prediccion", "")
        error = ""
    except (urllib.error.URLError, TimeoutError, ValueError) as exc:
        code, prediction, error = 0, "", str(exc)
    return {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "status": code,
        "elapsed_ms": round((time.perf_counter() - start) * 1000, 3),
        "prediction": prediction,
        "error": error,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", required=True)
    parser.add_argument("--image", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--repetitions", type=int, default=30)
    parser.add_argument("--timeout", type=float, default=120)
    args = parser.parse_args()
    if args.repetitions < 30:
        parser.error("Se requieren al menos 30 repeticiones válidas.")
    image = args.image.read_bytes()
    boundary = "NeuroScanBenchmark2026"
    filename = args.image.name
    body = (
        f"--{boundary}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"{filename}\"\r\n"
        "Content-Type: image/jpeg\r\n\r\n"
    ).encode() + image + f"\r\n--{boundary}--\r\n".encode()
    args.output.parent.mkdir(parents=True, exist_ok=True)

    # Registrar la primera petición por separado; solo es un arranque en frío
    # si el servicio estuvo inactivo y suspendido antes de este momento.
    first = request(args.url, body, boundary, args.timeout)
    rows = [request(args.url, body, boundary, args.timeout) for _ in range(args.repetitions)]
    with args.output.with_suffix(".csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(first))
        writer.writeheader()
        writer.writerows(rows)
    valid = [r["elapsed_ms"] for r in rows if r["status"] == 200 and r["prediction"]]
    summary = {
        "url": args.url,
        "image": args.image.name,
        "image_sha256": __import__("hashlib").sha256(image).hexdigest(),
        "requests": len(rows),
        "valid": len(valid),
        "success_rate": len(valid) / len(rows),
        "mean_ms": statistics.mean(valid) if valid else None,
        "median_ms": statistics.median(valid) if valid else None,
        "min_ms": min(valid) if valid else None,
        "max_ms": max(valid) if valid else None,
        "p95_ms": percentile(valid, 95) if valid else None,
        "first_request_separate": first,
        "first_request_cold_confirmed": False,
        "predictions": sorted({r["prediction"] for r in rows}),
    }
    args.output.with_suffix(".json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    if len(valid) < 30:
        raise SystemExit("Menos de 30 respuestas válidas.")


if __name__ == "__main__":
    main()
