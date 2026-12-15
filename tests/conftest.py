"""Tests never copy anything into the owner's Downloads (src/core/delivery.py)."""
import pytest


@pytest.fixture(autouse=True)
def _no_delivery(monkeypatch):
    monkeypatch.setenv("MEDIALAB_DELIVERY", "off")
