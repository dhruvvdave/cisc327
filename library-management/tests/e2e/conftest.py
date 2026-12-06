"""Shared setup for the Assignment 4 end-to-end (E2E) tests.

These tests drive a real Chromium browser (through pytest-playwright) against
the Library Management web UI over HTTP. They do NOT start the app themselves
and do NOT use Flask's test_client(): start the app first, either locally
(`python run.py`) or in Docker (`docker run --rm -p 5000:5000 cisc327-a4`),
then run `python -m pytest tests/e2e -v --headed`.

The app keeps its data in memory and the server keeps running between tests,
so no test may rely on data made by another test. Every test creates the
books and members it needs, gives them unique names, and finds them again
by those names (never by a hard-coded id).
"""

import os
import urllib.error
import urllib.request
import uuid

import pytest

DEFAULT_BASE_URL = "http://127.0.0.1:5000"


@pytest.fixture(scope="session")
def base_url(request):
    """Where the running app lives. Override with E2E_BASE_URL if needed.

    If the app is not running: when the E2E tests were asked for directly
    (`pytest tests/e2e ...`) the run stops with a clear message; during a
    plain `pytest` of the whole suite they are skipped so the unit tests
    still run on their own.
    """
    url = os.environ.get("E2E_BASE_URL", DEFAULT_BASE_URL).rstrip("/")
    try:
        urllib.request.urlopen(url + "/", timeout=5)
    except (urllib.error.URLError, OSError) as exc:
        message = (
            f"The app is not reachable at {url} ({exc}). Start it with "
            "`python run.py` or `docker run --rm -p 5000:5000 cisc327-a4` "
            "before running the E2E tests."
        )
        if any("e2e" in str(arg) for arg in request.config.args):
            pytest.exit(message, returncode=1)
        pytest.skip(message)
    return url


@pytest.fixture
def unique():
    """A short random tag so every test's data has names no other test uses."""
    return uuid.uuid4().hex[:8]
