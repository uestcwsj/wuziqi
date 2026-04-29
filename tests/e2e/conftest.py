import subprocess
import time

import pytest


@pytest.fixture(scope="session")
def live_server_url():
    process = subprocess.Popen(
        ["uvicorn", "backend.app.main:app", "--host", "127.0.0.1", "--port", "8000"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    time.sleep(1)
    yield "http://127.0.0.1:8000"
    process.terminate()
    process.wait(timeout=5)
