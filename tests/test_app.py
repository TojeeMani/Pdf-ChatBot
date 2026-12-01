"""Smoke test: the web page starts without errors."""
from pathlib import Path

from streamlit.testing.v1 import AppTest

APP = Path(__file__).resolve().parent.parent / "app.py"


def test_app_starts():
    app = AppTest.from_file(str(APP), default_timeout=60).run()

    assert not app.exception
    assert app.title[0].value == "Chat with Your Notes"
    assert app.info[0].value == "Upload a PDF to begin."
