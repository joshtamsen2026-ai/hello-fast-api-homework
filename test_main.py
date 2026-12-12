"""Tests for the Hello FastAPI service.

Every test drives the real application through FastAPI's ``TestClient``, so
routing, validation and JSON serialization are exercised exactly as a browser
or Swagger UI would see them. Run them from the project folder with ``pytest``.
"""

from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from main import app


@pytest.fixture
def client() -> Iterator[TestClient]:
    with TestClient(app) as test_client:
        yield test_client


def test_root_returns_welcome_message(client: TestClient) -> None:
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {"message": "Welcome to Hello FastAPI!"}


def test_hello_returns_plain_string_greeting(client: TestClient) -> None:
    response = client.get("/hello")

    assert response.status_code == 200
    assert response.json() == "Hello, FastAPI!"


def test_info_reports_the_metadata_shown_in_the_docs(client: TestClient) -> None:
    response = client.get("/info")
    docs_info = client.get("/openapi.json").json()["info"]

    assert response.status_code == 200
    info = response.json()
    assert info == {
        "name": docs_info["title"],
        "version": docs_info["version"],
        "description": docs_info.get("description"),
    }
    assert all(isinstance(value, str) and value for value in info.values())


def test_items_lists_example_items_with_unique_ids(client: TestClient) -> None:
    response = client.get("/items")

    assert response.status_code == 200
    items = response.json()
    assert isinstance(items, list)
    assert items, "expected at least one example item"
    for item in items:
        assert isinstance(item["id"], int)
        assert isinstance(item["name"], str)
        assert item["name"]
    assert len({item["id"] for item in items}) == len(items), "item ids must be unique"


@pytest.mark.parametrize("item_id", [1, 3, 42])
def test_read_item_includes_the_requested_item_id(
    client: TestClient, item_id: int
) -> None:
    response = client.get(f"/items/{item_id}")

    assert response.status_code == 200
    item = response.json()
    assert item["item_id"] == item_id
    assert isinstance(item["name"], str)
    assert item["name"]


def test_read_item_agrees_with_the_item_list(client: TestClient) -> None:
    listing = client.get("/items")
    assert listing.status_code == 200

    for listed in listing.json():
        item = client.get(f"/items/{listed['id']}").json()

        assert item["item_id"] == listed["id"]
        assert item["name"] == listed["name"]


@pytest.mark.parametrize("bad_id", ["abc", "1.5", "0", "-7"])
def test_read_item_rejects_ids_that_are_not_positive_integers(
    client: TestClient, bad_id: str
) -> None:
    response = client.get(f"/items/{bad_id}")

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["path", "item_id"]


def test_browser_favicon_request_does_not_404(client: TestClient) -> None:
    # Browsers fetch /favicon.ico on their own; a 404 there would show up as an
    # error in both the server log and the browser console.
    response = client.get("/favicon.ico")

    assert response.status_code == 204
    assert response.content == b""


def test_docs_describe_exactly_the_five_get_endpoints(client: TestClient) -> None:
    paths = client.get("/openapi.json").json()["paths"]

    assert {path: sorted(operations) for path, operations in paths.items()} == {
        "/": ["get"],
        "/hello": ["get"],
        "/info": ["get"],
        "/items": ["get"],
        "/items/{item_id}": ["get"],
    }
