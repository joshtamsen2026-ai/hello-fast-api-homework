"""Hello FastAPI: a first FastAPI service.

This exercise verifies three things, all visible in this file:

* route decorators (``@app.get``) map URLs to ordinary Python functions;
* a typed path parameter (``item_id: int``) is parsed and validated for us;
* type hints and docstrings become interactive documentation at ``/docs``.

Start the development server from this folder (it restarts on every save)::

    uvicorn main:app --reload --reload-delay 2

then open http://127.0.0.1:8000/docs and try each endpoint in Swagger UI.
(``--reload-delay 2`` avoids a Windows-only restart traceback; see README.md.)
"""

from typing import Annotated, Final

from fastapi import FastAPI, Path, Response, status
from pydantic import BaseModel, Field

APP_NAME: Final = "Hello FastAPI"
APP_VERSION: Final = "1.0.0"
APP_DESCRIPTION: Final = (
    "A first FastAPI service demonstrating route decorators, typed path "
    "parameters and auto-generated, interactive API documentation."
)

# How many example items GET /items lists. Every positive ID can still be
# fetched from GET /items/{item_id}.
EXAMPLE_ITEM_COUNT: Final = 3


# --- Response models ---------------------------------------------------------
# Using these as return types makes FastAPI validate every response and publish
# its exact JSON shape, with example values, in the generated docs.


class Message(BaseModel):
    """A response carrying one human-readable message."""

    message: str = Field(examples=["Welcome Josh to Hello FastAPI!"])


class AppInfo(BaseModel):
    """Public metadata about this application."""

    name: str = Field(examples=[APP_NAME])
    version: str = Field(examples=[APP_VERSION])
    description: str = Field(examples=[APP_DESCRIPTION])


class Item(BaseModel):
    """An item as it appears in the item list."""

    id: int = Field(ge=1, examples=[1])
    name: str = Field(examples=["Item 1"])


class ItemDetail(BaseModel):
    """A single item, keyed by the ``item_id`` taken from the request path."""

    item_id: int = Field(ge=1, examples=[42])
    name: str = Field(examples=["Item 42"])


# --- Application -------------------------------------------------------------

app = FastAPI(
    title=APP_NAME,
    version=APP_VERSION,
    description=APP_DESCRIPTION,
    openapi_tags=[
        {"name": "General", "description": "Welcome message, greeting and app info."},
        {"name": "Items", "description": "Example items: list them or fetch one."},
    ],
)


def _example_item_name(item_id: int) -> str:
    """Name an example item; shared by the list and detail endpoints."""
    return f"Item {item_id}"


@app.get("/", tags=["General"], summary="Welcome message")
async def read_root() -> Message:
    """Greet the caller and confirm the service is running."""
    return Message(message=f"Welcome to {APP_NAME}!")


@app.get("/hello", tags=["General"], summary="Plain string greeting")
async def say_hello() -> str:
    """Return a bare string, which FastAPI sends as a JSON string."""
    return "Hello, FastAPI!"


@app.get("/info", tags=["General"], summary="Application metadata")
async def read_info() -> AppInfo:
    """Describe this application: its name, version and purpose."""
    return AppInfo(name=APP_NAME, version=APP_VERSION, description=APP_DESCRIPTION)


@app.get("/items", tags=["Items"], summary="List example items")
async def list_items() -> list[Item]:
    """Return a fixed set of example items."""
    return [
        Item(id=item_id, name=_example_item_name(item_id))
        for item_id in range(1, EXAMPLE_ITEM_COUNT + 1)
    ]


@app.get("/items/{item_id}", tags=["Items"], summary="Get one item by ID")
async def read_item(
    item_id: Annotated[
        int,
        Path(
            ge=1,
            description="Positive whole number naming the item.",
            # Pre-fills the box when you click "Try it out" in Swagger UI.
            openapi_examples={"sample": {"summary": "A sample item ID", "value": 42}},
        ),
    ],
) -> ItemDetail:
    """Return the item with the given ID.

    There is no database in this exercise, so every positive ID resolves to an
    example item named after it. An ID that is not a positive integer (such as
    `abc`, `1.5` or `0`) is rejected with **422** before this function runs.
    """
    return ItemDetail(item_id=item_id, name=_example_item_name(item_id))


@app.get("/favicon.ico", include_in_schema=False)
async def favicon() -> Response:
    """Answer the icon request browsers make on their own, so it never logs a 404."""
    return Response(status_code=status.HTTP_204_NO_CONTENT)


if __name__ == "__main__":
    import uvicorn

    # Same dev server as the docstring's command, for `python main.py` or VS
    # Code's Run button. reload_delay=2.0: on Windows uvicorn restarts workers
    # with Ctrl+C, and one that hits a worker still starting up prints a traceback.
    uvicorn.run("main:app", reload=True, reload_delay=2.0)
