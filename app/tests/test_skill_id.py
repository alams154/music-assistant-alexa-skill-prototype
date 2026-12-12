import pytest

pytest.importorskip("flask")

import skill_id_store
from alexa_api import create_alexa_app

SKILL_ID = "amzn1.ask.skill.00000000-1111-2222-3333-444444444444"


@pytest.fixture
def ask_dir(tmp_path, monkeypatch):
    monkeypatch.setenv("ASK_CREDENTIALS_DIR", str(tmp_path))
    monkeypatch.delenv("SKILL_ID", raising=False)
    return tmp_path


def _save(ask_dir, text):
    (ask_dir / skill_id_store.SKILL_ID_FILE_NAME).write_text(text, encoding="utf-8")


def test_no_skill_id_yet(ask_dir):
    assert skill_id_store.get_skill_id() == ""


def test_skill_id_saved_by_setup(ask_dir):
    _save(ask_dir, SKILL_ID + "\n")
    assert skill_id_store.get_skill_id() == SKILL_ID


def test_environment_wins_over_saved_id(ask_dir, monkeypatch):
    _save(ask_dir, SKILL_ID)
    monkeypatch.setenv("SKILL_ID", "amzn1.ask.skill.from-env")
    assert skill_id_store.get_skill_id() == "amzn1.ask.skill.from-env"


@pytest.mark.parametrize("text", ["", "garbage", "amzn1.ask.account.X"])
def test_unusable_saved_id_is_ignored(ask_dir, text):
    _save(ask_dir, text)
    assert skill_id_store.get_skill_id() == ""


@pytest.mark.parametrize(("saved", "expected"), [(SKILL_ID, SKILL_ID), (None, None)])
def test_intents_report_the_skill_id(ask_dir, monkeypatch, saved, expected):
    monkeypatch.setenv("LOCALE", "en-US")
    if saved:
        _save(ask_dir, saved)
    answer = create_alexa_app().test_client().get("/intents").get_json()
    assert answer["skillId"] == expected
    assert answer["invocationName"]
    assert answer["intents"]
