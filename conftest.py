import json
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

from config.settings import DEMO_PORT, HEADLESS, RAG_URL
from reporters.quality_reporter import finish_run, start_run


def pytest_sessionstart(session):
    start_run()


def pytest_sessionfinish(session, exitstatus):
    finish_run()


@pytest.fixture(scope="session")
def browser_type_launch_args(browser_type_launch_args):
    return {**browser_type_launch_args, "headless": HEADLESS}


@pytest.fixture(scope="session")
def rag_base_url():
    if RAG_URL:
        yield RAG_URL.rstrip("/") + "/"
        return
    root = Path(__file__).parent / "demo-rag"
    handler = partial(SimpleHTTPRequestHandler, directory=str(root))
    server = ThreadingHTTPServer(("127.0.0.1", DEMO_PORT), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    yield "http://127.0.0.1:%s/" % DEMO_PORT
    server.shutdown()
    thread.join(timeout=2)


@pytest.fixture(scope="session")
def rag_cases():
    path = Path(__file__).parent / "testdata" / "rag_cases.json"
    return json.loads(path.read_text(encoding="utf-8"))
