import os
import sys

# 必须在导入 main / app 之前设置，以便 Settings 与路由限流开关生效
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

os.environ.setdefault("ENVIRONMENT", "dev")
os.environ["FASTAPIADMIN_PYTEST"] = "1"

import pytest
from fastapi.testclient import TestClient

from main import create_app

app = create_app()


@pytest.fixture(scope="module")
def test_client():
    with TestClient(app) as client:
        yield client
