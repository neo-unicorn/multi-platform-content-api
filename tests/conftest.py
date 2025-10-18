import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch
import os

# Set test environment variables
os.environ["SECRET_KEY"] = "test-secret-key-for-testing-only"
os.environ["X_CLIENT_ID"] = "test-x-client-id"
os.environ["X_CLIENT_SECRET"] = "test-x-client-secret"
os.environ["FACEBOOK_CLIENT_ID"] = "test-facebook-client-id"
os.environ["FACEBOOK_CLIENT_SECRET"] = "test-facebook-client-secret"

from app.main import app


@pytest.fixture
def client():
    """Create a test client for the FastAPI application."""
    return TestClient(app)


@pytest.fixture
def mock_token_header():
    """Mock the token header dependency for testing."""
    with patch('app.dependencies.get_token_header') as mock:
        mock.return_value = None
        yield mock