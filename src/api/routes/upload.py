import shutil
from pathlib import Path

from fastapi import APIRouter, File, Form, UploadFile

router = APIRouter()

@router.post("/api/upload")
async def upload_file(
    file: UploadFile = File(...),
    account_id: str = Form(...)
):
    target_dir = Path("data/raw") / account_id
    target_dir.mkdir(parents=True, exist_ok=True)

    file_path = target_dir / file.filename
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    return {
        "status": "success",
        "file_path": str(file_path),
        "account_id": account_id
    }
