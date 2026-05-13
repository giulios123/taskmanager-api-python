"""
Fixtures comuni per i test.
Reset dello storage in-memory tra un test e l'altro.
"""

from unittest.mock import MagicMock

import azure.functions as func
import pytest


@pytest.fixture(autouse=True)
def reset_store():
    """Reset dello storage in-memory prima e dopo ogni test."""
    from function_app import _lock, _tasks

    with _lock:
        _tasks.clear()
    yield
    with _lock:
        _tasks.clear()


def _build_request(
    method: str = "GET",
    body=None,
    route_params: dict | None = None,
    params: dict | None = None,
):
    req = MagicMock(spec=func.HttpRequest)
    req.method = method
    req.route_params = route_params or {}
    req.params = params or {}

    if body is None:
        req.get_json = MagicMock(side_effect=ValueError("no body"))
    else:
        req.get_json = MagicMock(return_value=body)

    return req


@pytest.fixture
def make_request():
    """Factory per costruire HttpRequest mockate."""
    return _build_request
