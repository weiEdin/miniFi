### Task 3.6: Create file upload endpoint

**Files:**
- Create: `src/api/routes/upload.py`
- Modify: `src/api/app.py`
- Test: `tests/api/test_upload.py`

**Interfaces:**
- Consumes: FastAPI `UploadFile`, file system operations
- Produces: `POST /api/upload`

- [ ] **Step 1: Write the failing test**

```python
# tests/api/test_upload.py
import pytest
from fastapi.testclient import TestClient
from src.api.app import create_app
import io

client = TestClient(create_app())

def test_upload_file():
    # Create a test CSV file
    csv_content = b"date,description,amount\n2026-07-15,Test,100"
    
    response = client.post(
        "/api/upload",
        files={"file": ("test.csv", io.BytesIO(csv_content), "text/csv")},
        data={"account_id": "acct_barclays"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/api/test_upload.py -v`
Expected: FAIL with "404 Not Found"

- [ ] **Step 3: Write minimal implementation**

```python
# src/api/routes/upload.py
from fastapi import APIRouter, UploadFile, File, Form
from pathlib import Path
import shutil

router = APIRouter()

@router.post("/api/upload")
async def upload_file(
    file: UploadFile = File(...),
    account_id: str = Form(...)
):
    # Create target directory
    target_dir = Path("data/raw") / account_id
    target_dir.mkdir(parents=True, exist_ok=True)
    
    # Save file
    file_path = target_dir / file.filename
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    return {
        "status": "success",
        "file_path": str(file_path),
        "account_id": account_id
    }
```

```python
# src/api/app.py - add router
from src.api.routes.upload import router as upload_router
app.include_router(upload_router)
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/api/test_upload.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add src/api/routes/upload.py src/api/app.py tests/api/test_upload.py
git commit -m "feat: add file upload endpoint"
```

---

## Phase 4: Analyzers Integration

