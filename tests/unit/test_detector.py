from pathlib import Path

from src.plugins.ingestors.detector import FileDetector


def test_detector_returns_none():
    detector = FileDetector()
    assert detector.detect(Path("/some/file.csv")) is None
    assert detector.detect(Path("/some/file.pdf")) is None
