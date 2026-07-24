from pathlib import Path

from src.core.backfill.batch_import import BatchImportRunner, FileResult, ImportResult


def test_import_directory_with_files(tmp_path):
    (tmp_path / "a.csv").write_text("date,amount\n2024-01-01,100\n")
    (tmp_path / "b.csv").write_text("date,amount\n2024-02-01,200\n")
    sub = tmp_path / "sub"
    sub.mkdir()
    (sub / "c.txt").write_text("hello")

    runner = BatchImportRunner()
    result = runner.import_directory(tmp_path)

    assert result.files_processed == 3
    assert result.files_skipped == 3
    assert result.files_imported == 0
    assert result.total_records == 0
    assert len(result.results) == 3
    assert all(isinstance(r, FileResult) for r in result.results)
    assert all(r.status == "skipped" for r in result.results)


def test_import_nonexistent_directory():
    runner = BatchImportRunner()
    result = runner.import_directory(Path("/nonexistent/path/xyz"))

    assert result.files_processed == 0
    assert result.files_skipped == 0
    assert result.files_imported == 0
    assert result.total_records == 0
    assert len(result.results) == 0
