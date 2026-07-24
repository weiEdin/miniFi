import os
import tempfile

import pytest

from src.core.migration import get_alembic_config, run_migrations


def test_run_migrations():
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = os.path.join(tmpdir, "test.db")
        db_url = f"sqlite:///{db_path}"
        run_migrations(db_url)
        assert os.path.exists(db_path)
