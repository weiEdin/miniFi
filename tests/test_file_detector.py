import pytest

from src.plugins.ingestors.detector import FileDetector


@pytest.fixture
def csv_file(tmp_path):
    csv_file = tmp_path / "statement.csv"
    csv_file.write_text("Date,Description,Amount\n2024-01-15,Test,100\n")
    return csv_file


@pytest.fixture
def txt_file(tmp_path):
    txt_file = tmp_path / "readme.txt"
    txt_file.write_text("Not a bank statement")
    return txt_file


def test_detect_csv_returns_parser_id(csv_file):
    detector = FileDetector()
    result = detector.detect(csv_file)
    assert result == "csv_parser"


def test_detect_unknown_returns_none(txt_file):
    detector = FileDetector()
    result = detector.detect(txt_file)
    assert result is None


def test_detect_nonexistent_returns_none(tmp_path):
    detector = FileDetector()
    result = detector.detect(tmp_path / "missing.csv")
    assert result is None


def test_detect_batch_returns_dict(tmp_path):
    (tmp_path / "a.csv").write_text("Date,Amount\n2024-01-01,100\n")
    (tmp_path / "b.txt").write_text("Not CSV")

    detector = FileDetector()
    results = detector.detect_batch(tmp_path)

    assert isinstance(results, dict)
    assert len(results) == 2
    assert results["a.csv"] == "csv_parser"
    assert results["b.txt"] is None
