import pytest

from src.core.data.paths import DataPaths


@pytest.fixture
def data_paths(tmp_path):
    return DataPaths(base_dir=str(tmp_path))


def test_ensure_structure_creates_directories(data_paths):
    data_paths.ensure_structure(["barclays", "chase"])

    assert (data_paths.base_dir / "raw" / "barclays").exists()
    assert (data_paths.base_dir / "raw" / "chase").exists()
    assert (data_paths.base_dir / "processing" / "barclays").exists()
    assert (data_paths.base_dir / "processing" / "chase").exists()
    assert (data_paths.base_dir / "processed" / "barclays").exists()
    assert (data_paths.base_dir / "processed" / "chase").exists()
    assert (data_paths.base_dir / "failed" / "barclays").exists()
    assert (data_paths.base_dir / "failed" / "chase").exists()
    assert (data_paths.base_dir / "parsed" / "barclays").exists()
    assert (data_paths.base_dir / "parsed" / "chase").exists()


def test_ensure_structure_is_idempotent(data_paths):
    data_paths.ensure_structure(["barclays"])
    # Calling again should not raise
    data_paths.ensure_structure(["barclays"])
    assert (data_paths.base_dir / "raw" / "barclays").exists()


def test_get_raw_dir_returns_path(data_paths):
    path = data_paths.get_raw_dir("barclays")
    assert path == data_paths.base_dir / "raw" / "barclays"


def test_get_processing_dir_returns_path(data_paths):
    path = data_paths.get_processing_dir("chase")
    assert path == data_paths.base_dir / "processing" / "chase"


def test_get_processed_dir_returns_path(data_paths):
    path = data_paths.get_processed_dir("barclays")
    assert path == data_paths.base_dir / "processed" / "barclays"


def test_get_failed_dir_returns_path(data_paths):
    path = data_paths.get_failed_dir("chase")
    assert path == data_paths.base_dir / "failed" / "chase"


def test_get_parsed_dir_returns_path(data_paths):
    path = data_paths.get_parsed_dir("barclays")
    assert path == data_paths.base_dir / "parsed" / "barclays"


def test_default_base_dir_is_data():
    from pathlib import Path

    paths = DataPaths()
    assert paths.base_dir == Path("data")
