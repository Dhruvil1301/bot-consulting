import logging
from fastapi.testclient import TestClient
from app.main import app

logger = logging.getLogger(__name__)

client = TestClient(app)


def test_health():
    logger.info("Running health check test")
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"
    logger.info("Health check test passed")