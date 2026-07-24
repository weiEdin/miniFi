import io

from fastapi.testclient import TestClient

from src.api.app import create_app

client = TestClient(create_app())


def test_upload_file():
    csv_content = b"date,description,amount\n2026-07-15,Test,100"

    response = client.post(
        "/api/upload",
        files={"file": ("test.csv", io.BytesIO(csv_content), "text/csv")},
        data={"account_id": "acct_barclays"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
    assert "file_path" in data
    assert data["account_id"] == "acct_barclays"
