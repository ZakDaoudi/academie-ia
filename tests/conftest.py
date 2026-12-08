import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from academie.content import load_content

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="session")
def content():
    return load_content(ROOT / "content")


class FakeChat:
    """Faux client OpenAI : renvoie une réponse JSON fournie par le test."""

    def __init__(self, payload: dict):
        self.payload = payload
        self.calls: list[dict] = []
        self.chat = SimpleNamespace(completions=SimpleNamespace(create=self._create))

    def _create(self, **kwargs):
        self.calls.append(kwargs)
        return SimpleNamespace(
            choices=[SimpleNamespace(message=SimpleNamespace(content=json.dumps(self.payload)))],
            usage=SimpleNamespace(prompt_tokens=100, completion_tokens=50),
        )


@pytest.fixture
def fake_chat():
    return FakeChat
