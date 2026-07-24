import csv
import json
from pathlib import Path

from src.plugins.ingestors.base import IngestorBase, ParsedRecord


class CsvParser(IngestorBase):
    parser_id = "csv_parser"
    parser_name = "Generic CSV Parser"

    def detect(self, file_path: Path) -> bool:
        if not file_path.exists():
            return False

        if file_path.suffix.lower() != ".csv":
            return False

        try:
            with open(file_path, encoding="utf-8") as f:
                reader = csv.reader(f)
                header = next(reader, None)

                if not header:
                    return False

                header_lower = [h.lower() for h in header]
                has_date = any("date" in h for h in header_lower)
                has_amount = any(
                    "amount" in h or "debit" in h or "credit" in h
                    for h in header_lower
                )

                return has_date and has_amount
        except Exception:
            return False

    def parse(self, file_path: Path) -> list[ParsedRecord]:
        records = []

        with open(file_path, encoding="utf-8") as f:
            reader = csv.DictReader(f)

            for row in reader:
                date = row.get("Date", row.get("date", ""))
                description = row.get(
                    "Description",
                    row.get("description", row.get("Narrative", "")),
                )
                amount = float(
                    row.get("Amount", row.get("amount", row.get("Debit", 0)))
                )
                balance = float(
                    row.get("Balance", row.get("balance", 0))
                )

                record_data = {
                    "date": date,
                    "description": description,
                    "amount": amount,
                    "balance": balance,
                    "currency": "GBP",
                }

                records.append(
                    ParsedRecord(
                        source_type="csv_transaction",
                        raw_json=json.dumps(record_data),
                        confidence=0.9,
                    )
                )

        return records
