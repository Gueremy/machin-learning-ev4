"""Iniciar Uvicorn en un puerto efímero y medir 30 peticiones HTTP locales reales."""
import sys
import threading
import time
from pathlib import Path

import uvicorn

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from app import app
from scripts.benchmark_http import main as benchmark_main


def main():
    config = uvicorn.Config(app, host="127.0.0.1", port=0, log_level="warning", access_log=False)
    server = uvicorn.Server(config)
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    deadline = time.monotonic() + 30
    while not server.started and thread.is_alive() and time.monotonic() < deadline:
        time.sleep(0.05)
    if not server.started:
        raise RuntimeError("Uvicorn no inició")
    port = server.servers[0].sockets[0].getsockname()[1]
    sys.argv = [
        "benchmark_http.py", "--url", f"http://127.0.0.1:{port}",
        "--image", str(ROOT / "evidencias/ejemplos/Te-gl_10.jpg"),
        "--output", str(ROOT / "evidencias/http_local"),
        "--repetitions", "30",
    ]
    try:
        benchmark_main()
    finally:
        server.should_exit = True
        thread.join(timeout=10)


if __name__ == "__main__":
    main()
