import hashlib
from datetime import datetime
from pathlib import Path

from fastapi import APIRouter
from pydantic import BaseModel

from src.core.db import get_session
from src.core.models import Document, SourceRecord
from src.plugins.ingestors.detector import FileDetector

router = APIRouter()


class ImportRequest(BaseModel):
    account_id: str
    file_path: str


class ImportResponse(BaseModel):
    status: str
    records_imported: int
    message: str


@router.post("/api/import", response_model=ImportResponse)
def import_file(request: ImportRequest) -> ImportResponse:
    file_path = Path(request.file_path)

    if not file_path.exists():
        return ImportResponse(
            status="error",
            records_imported=0,
            message=f"File not found: {request.file_path}",
        )

    detector = FileDetector()
    parser_id = detector.detect(file_path)

    if not parser_id:
        return ImportResponse(
            status="error",
            records_imported=0,
            message="No parser found for this file format",
        )

    file_hash = hashlib.md5(file_path.read_bytes()).hexdigest()

    with get_session() as session:
        existing = (
            session.query(Document)
            .filter_by(account_id=request.account_id, file_path=str(file_path))
            .first()
        )

        if existing:
            return ImportResponse(
                status="skipped",
                records_imported=0,
                message=f"File already imported: {file_path.name}",
            )

        from src.plugins.ingestors.csv_parser import CsvParser

        parser = CsvParser()
        records = parser.parse(file_path)

        doc = Document(
            id=f"doc-{file_hash[:12]}",
            account_id=request.account_id,
            file_path=str(file_path),
            file_type=file_path.suffix.lstrip("."),
            import_date=datetime.now().isoformat(),
            parser=parser_id,
            confidence=0.9,
            review_status="pending",
        )
        session.add(doc)

        for record in records:
            source_record = SourceRecord(
                id=f"src-{hashlib.md5(record.raw_json.encode()).hexdigest()[:12]}",
                document_id=doc.id,
                source_type=record.source_type,
                raw_json=record.raw_json,
                confidence=record.confidence,
                review_status="pending",
            )
            session.add(source_record)

        return ImportResponse(
            status="success",
            records_imported=len(records),
            message=f"Imported {len(records)} records from {file_path.name}",
        )
