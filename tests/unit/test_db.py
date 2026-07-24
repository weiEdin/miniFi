import os
import tempfile

import pytest

from src.core.db import get_engine, get_session, init_db, reset_db


def test_init_db_creates_file():
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = os.path.join(tmpdir, "test.db")
        init_db(db_path)
        assert os.path.exists(db_path)
        reset_db()


def test_get_session_works():
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = os.path.join(tmpdir, "test.db")
        init_db(db_path)
        with get_session() as session:
            assert session is not None
        reset_db()


def test_reset_db_clears_state():
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = os.path.join(tmpdir, "test.db")
        init_db(db_path)
        reset_db()
        with pytest.raises(RuntimeError):
            get_engine()
