"""
Contract tests for Task Management API.

Verifies OpenAPI compliance, response format consistency,
and API contract adherence across all endpoints.
"""

import pytest
from typing import Any
from uuid import uuid4

from fastapi.testclient import TestClient
from fastapi import FastAPI

from src.main import create_application


@pytest.fixture(scope="module")
def app() -> FastAPI:
    """Create the FastAPI application for testing."""
    return create_application()


@pytest.fixture(scope="module")
def client(app: FastAPI) -> TestClient:
    """Create a test client for the API."""
    # Don't use base_url to allow access to all endpoints including /health
    return TestClient(app, raise_server_exceptions=False, follow_redirects=False)


@pytest.fixture
def valid_user_id() -> str:
    """Generate a valid UUID string for testing."""
    return str(uuid4())


class TestOpenAPISpecification:
    """Test OpenAPI specification compliance."""

    def test_openapi_json_exists(self, client: TestClient) -> None:
        """Test that OpenAPI JSON is available."""
        response = client.get("/openapi.json")
        
        assert response.status_code == 200
        assert response.headers["content-type"] == "application/json"
        
        openapi = response.json()
        assert "openapi" in openapi
        assert openapi["openapi"].startswith("3.")
        assert "info" in openapi
        assert "paths" in openapi

    def test_openapi_info_present(self, client: TestClient) -> None:
        """Test that OpenAPI info section is complete."""
        response = client.get("/openapi.json")
        openapi = response.json()
        
        info = openapi["info"]
        assert "title" in info
        assert "version" in info
        assert info["title"] == "Task Management API"

    def test_openapi_security_schemes(self, client: TestClient) -> None:
        """Test that security schemes are defined."""
        response = client.get("/openapi.json")
        openapi = response.json()
        
        assert "components" in openapi
        assert "securitySchemes" in openapi["components"]
        
        security_schemes = openapi["components"]["securitySchemes"]
        # Check for any OAuth2 or Bearer auth scheme
        has_auth_scheme = any(
            scheme.get("type") in ["http", "oauth2"]
            for scheme in security_schemes.values()
        )
        assert has_auth_scheme, "Should have at least one auth scheme"

    def test_openapi_task_schemas(self, client: TestClient) -> None:
        """Test that task schemas are defined in OpenAPI."""
        response = client.get("/openapi.json")
        openapi = response.json()
        
        schemas = openapi["components"]["schemas"]
        
        # Check for required schemas
        assert "Task" in schemas or any("Task" in key for key in schemas.keys())
        
    def test_openapi_api_response_schema(self, client: TestClient) -> None:
        """Test that APIResponse schema is defined."""
        response = client.get("/openapi.json")
        openapi = response.json()
        
        schemas = openapi["components"]["schemas"]
        
        # Check for APIResponse or similar wrapper schema
        has_api_response = any(
            "APIResponse" in key or "api_response" in key.lower()
            for key in schemas.keys()
        )
        assert has_api_response, "APIResponse schema should be defined"


class TestAPIResponseFormat:
    """Test standardized API response format compliance."""

    def test_health_endpoint_format(self, client: TestClient) -> None:
        """Test health endpoint returns expected format."""
        response = client.get("/health")
        
        assert response.status_code == 200
        data = response.json()
        
        # Health endpoint has its own format
        assert "status" in data
        assert data["status"] == "healthy"

    def test_root_endpoint_format(self, client: TestClient) -> None:
        """Test root endpoint returns expected format."""
        response = client.get("/")
        
        assert response.status_code == 200
        data = response.json()
        
        assert "name" in data
        assert "version" in data

    def test_error_response_format(self, client: TestClient, valid_user_id: str) -> None:
        """Test that error responses follow standard format."""
        # Request without auth should return error
        response = client.get(f"/api/{valid_user_id}/tasks")
        
        assert response.status_code == 401
        data = response.json()
        
        # Check error response structure
        assert "detail" in data
        detail = data["detail"]
        
        # The detail should contain error information
        assert isinstance(detail, dict) or isinstance(detail, str)

    def test_validation_error_format(self, client: TestClient, valid_user_id: str) -> None:
        """Test validation error response format."""
        # First get a token (we'll use a mock approach)
        # For contract testing, we test the structure
        
        # Create task with invalid data (empty title)
        headers = {"Authorization": "Bearer invalid-token-for-structure-test"}
        response = client.post(
            f"/api/{valid_user_id}/tasks",
            headers=headers,
            json={"title": ""},
        )
        
        # Should be 400 or 401 (depending on auth check order)
        assert response.status_code in [400, 401, 422]


class TestEndpointContracts:
    """Test endpoint contract compliance."""

    def test_health_endpoint_exists(self, client: TestClient) -> None:
        """Test that health endpoint exists and is accessible."""
        response = client.get("/health")
        
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"

    def test_docs_endpoint_exists(self, client: TestClient) -> None:
        """Test that Swagger docs endpoint exists."""
        response = client.get("/docs")
        
        assert response.status_code == 200
        assert "text/html" in response.headers["content-type"]

    def test_redoc_endpoint_exists(self, client: TestClient) -> None:
        """Test that ReDoc endpoint exists."""
        response = client.get("/redoc")
        
        assert response.status_code == 200
        assert "text/html" in response.headers["content-type"]

    def test_tasks_endpoint_requires_auth(self, client: TestClient, valid_user_id: str) -> None:
        """Test that tasks endpoint requires authentication."""
        response = client.get(f"/api/{valid_user_id}/tasks")
        
        assert response.status_code == 401

    def test_create_task_endpoint_exists(self, client: TestClient, valid_user_id: str) -> None:
        """Test that create task endpoint exists."""
        # With invalid token, should get 401, not 404
        headers = {"Authorization": "Bearer test-token"}
        response = client.post(
            f"/api/{valid_user_id}/tasks",
            headers=headers,
            json={"title": "Test"},
        )
        
        # Should be 401 (unauthorized) not 404 (not found)
        assert response.status_code in [401, 403]

    def test_list_tasks_endpoint_exists(self, client: TestClient, valid_user_id: str) -> None:
        """Test that list tasks endpoint exists."""
        headers = {"Authorization": "Bearer test-token"}
        response = client.get(
            f"/api/{valid_user_id}/tasks",
            headers=headers,
        )
        
        assert response.status_code in [401, 403]

    def test_get_task_endpoint_exists(self, client: TestClient, valid_user_id: str) -> None:
        """Test that get task endpoint exists."""
        task_id = str(uuid4())
        headers = {"Authorization": "Bearer test-token"}
        response = client.get(
            f"/api/{valid_user_id}/tasks/{task_id}",
            headers=headers,
        )
        
        assert response.status_code in [401, 403]

    def test_update_task_endpoint_exists(self, client: TestClient, valid_user_id: str) -> None:
        """Test that update task endpoint exists."""
        task_id = str(uuid4())
        headers = {"Authorization": "Bearer test-token"}
        response = client.put(
            f"/api/{valid_user_id}/tasks/{task_id}",
            headers=headers,
            json={"title": "Updated"},
        )
        
        assert response.status_code in [401, 403]

    def test_delete_task_endpoint_exists(self, client: TestClient, valid_user_id: str) -> None:
        """Test that delete task endpoint exists."""
        task_id = str(uuid4())
        headers = {"Authorization": "Bearer test-token"}
        response = client.delete(
            f"/api/{valid_user_id}/tasks/{task_id}",
            headers=headers,
        )
        
        assert response.status_code in [401, 403]

    def test_toggle_completion_endpoint_exists(self, client: TestClient, valid_user_id: str) -> None:
        """Test that toggle completion endpoint exists."""
        task_id = str(uuid4())
        headers = {"Authorization": "Bearer test-token"}
        response = client.patch(
            f"/api/{valid_user_id}/tasks/{task_id}/complete",
            headers=headers,
        )
        
        assert response.status_code in [401, 403]


class TestHTTPMethods:
    """Test HTTP method compliance."""

    def test_health_get_only(self, client: TestClient) -> None:
        """Test health endpoint only accepts GET."""
        # GET should work
        get_response = client.get("/health")
        assert get_response.status_code == 200
        
        # POST should not be allowed (405 or 404)
        post_response = client.post("/health")
        assert post_response.status_code in [405, 404, 401]

    def test_tasks_post_creates_resource(self, client: TestClient, valid_user_id: str) -> None:
        """Test POST on tasks endpoint (contract test for method)."""
        headers = {"Authorization": "Bearer test-token"}
        response = client.post(
            f"/api/{valid_user_id}/tasks",
            headers=headers,
            json={"title": "Test Task"},
        )
        
        # Should be auth error, not method error
        assert response.status_code in [401, 403]

    def test_tasks_get_lists_resources(self, client: TestClient, valid_user_id: str) -> None:
        """Test GET on tasks endpoint (contract test for method)."""
        headers = {"Authorization": "Bearer test-token"}
        response = client.get(
            f"/api/{valid_user_id}/tasks",
            headers=headers,
        )
        
        # Should be auth error, not method error
        assert response.status_code in [401, 403]


class TestPathParameters:
    """Test path parameter handling."""

    def test_user_id_uuid_format(self, client: TestClient) -> None:
        """Test that user_id accepts UUID format."""
        valid_uuid = str(uuid4())
        headers = {"Authorization": "Bearer test-token"}
        
        response = client.get(
            f"/api/{valid_uuid}/tasks",
            headers=headers,
        )
        
        # Should process the request (auth error expected, not format error)
        assert response.status_code in [401, 403]

    def test_task_id_uuid_format(self, client: TestClient, valid_user_id: str) -> None:
        """Test that task_id accepts UUID format."""
        valid_uuid = str(uuid4())
        headers = {"Authorization": "Bearer test-token"}
        
        response = client.get(
            f"/api/{valid_user_id}/tasks/{valid_uuid}",
            headers=headers,
        )
        
        # Should process the request (auth error expected, not format error)
        assert response.status_code in [401, 403]


class TestSecurityContracts:
    """Test security contract compliance."""

    def test_bearer_token_required(self, client: TestClient, valid_user_id: str) -> None:
        """Test that Bearer token is required."""
        # No auth header
        response = client.get(f"/api/{valid_user_id}/tasks")
        
        assert response.status_code == 401
        assert "WWW-Authenticate" in response.headers
        assert "Bearer" in response.headers["WWW-Authenticate"]

    def test_invalid_token_rejected(self, client: TestClient, valid_user_id: str) -> None:
        """Test that invalid tokens are rejected."""
        headers = {"Authorization": "Bearer invalid-token-xyz"}
        response = client.get(
            f"/api/{valid_user_id}/tasks",
            headers=headers,
        )
        
        assert response.status_code == 401

    def test_malformed_auth_header_rejected(self, client: TestClient, valid_user_id: str) -> None:
        """Test that malformed auth headers are rejected."""
        # Missing "Bearer" prefix
        headers = {"Authorization": "invalid-token"}
        response = client.get(
            f"/api/{valid_user_id}/tasks",
            headers=headers,
        )
        
        assert response.status_code == 401


class TestContentTypeContracts:
    """Test content type compliance."""

    def test_json_content_type_for_api(self, client: TestClient, valid_user_id: str) -> None:
        """Test that API endpoints accept JSON content type."""
        headers = {
            "Authorization": "Bearer test-token",
            "Content-Type": "application/json",
        }
        response = client.post(
            f"/api/{valid_user_id}/tasks",
            headers=headers,
            json={"title": "Test"},
        )
        
        # Should process (auth error expected)
        assert response.status_code in [401, 403]

    def test_openapi_json_content_type(self, client: TestClient) -> None:
        """Test that OpenAPI endpoint returns JSON."""
        response = client.get("/openapi.json")
        
        assert response.status_code == 200
        assert "application/json" in response.headers["content-type"]


class TestErrorCodes:
    """Test HTTP error code compliance."""

    def test_401_for_missing_auth(self, client: TestClient, valid_user_id: str) -> None:
        """Test 401 is returned for missing authentication."""
        response = client.get(f"/api/{valid_user_id}/tasks")
        
        assert response.status_code == 401

    def test_404_structure(self, client: TestClient, valid_user_id: str) -> None:
        """Test 404 response structure (when authenticated)."""
        # This tests that 404s exist in the API contract
        # We can't fully test without a valid token, but we verify the endpoint exists
        task_id = str(uuid4())
        headers = {"Authorization": "Bearer test-token"}
        
        response = client.get(
            f"/api/{valid_user_id}/tasks/{task_id}",
            headers=headers,
        )
        
        # Should be auth error since token is invalid
        assert response.status_code in [401, 403]
