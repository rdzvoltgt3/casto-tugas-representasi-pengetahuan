import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.config import DEFAULT_KB, Settings  # noqa: E402
from app.kb import get_kb  # noqa: E402
from app.nlu import Parser  # noqa: E402


@pytest.fixture(scope="session")
def kb():
    return get_kb(str(DEFAULT_KB))


@pytest.fixture(scope="session")
def parser(kb):
    return Parser(kb)


def make_client(**env):
    from fastapi.testclient import TestClient
    from app.main import create_app
    s = Settings()
    for k, v in env.items():
        object.__setattr__(s, k, v)
    return TestClient(create_app(s))
