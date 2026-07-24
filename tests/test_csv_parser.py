import json
from pathlib import Path

import pytest

from src.plugins.ingestors.base import ParsedRecord
from src.plugins.ingestors.csv_parser import CsvParser


@pytest.fixture
def sample_csv():
    return Path("tests/fixtures/sample_bank_statement.csv")


def test_detect_returns_true_for_csv(sample_csv):
    parser = CsvParser()
    assert parser.detect(sample_csv) is True


def test_detect_returns_false_for_txt(tmp_path):
    txt_file = tmp_path / "test.txt"
    txt_file.write_text("Not a CSV file")
    parser = CsvParser()
    assert parser.detect(txt_file) is False


def test_detect_returns_false_for_non_existent(tmp_path):
    parser = CsvParser()
    assert parser.detect(tmp_path / "nonexistent.csv") is False


def test_detect_returns_false_for_csv_without_headers(tmp_path):
    no_header = tmp_path / "noheader.csv"
    no_header.write_text("foo,bar\n1,2\n")
    parser = CsvParser()
    assert parser.detect(no_header) is False


def test_parse_returns_list(sample_csv):
    parser = CsvParser()
    records = parser.parse(sample_csv)

    assert isinstance(records, list)
    assert len(records) == 3


def test_each_record_is_parsed_record(sample_csv):
    parser = CsvParser()
    records = parser.parse(sample_csv)

    assert all(isinstance(r, ParsedRecord) for r in records)


def test_parse_extracts_date(sample_csv):
    parser = CsvParser()
    records = parser.parse(sample_csv)

    first_record = json.loads(records[0].raw_json)
    assert first_record["date"] == "2024-01-15"


def test_parse_extracts_amount(sample_csv):
    parser = CsvParser()
    records = parser.parse(sample_csv)

    first_record = json.loads(records[0].raw_json)
    assert first_record["amount"] == -45.99


def test_parse_extracts_description(sample_csv):
    parser = CsvParser()
    records = parser.parse(sample_csv)

    first_record = json.loads(records[0].raw_json)
    assert first_record["description"] == "Amazon UK"


def test_parse_extracts_balance(sample_csv):
    parser = CsvParser()
    records = parser.parse(sample_csv)

    first_record = json.loads(records[0].raw_json)
    assert first_record["balance"] == 1234.56
