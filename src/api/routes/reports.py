from fastapi import APIRouter

router = APIRouter()

REPORTS = [
    {
        "id": "weekly_check",
        "name": "Weekly Health Check",
        "last_generated": None,
        "status": "pending",
    },
    {
        "id": "monthly_cfo",
        "name": "Monthly CFO Report",
        "last_generated": None,
        "status": "pending",
    },
]


@router.get("/api/reports")
def get_reports():
    return {"reports": REPORTS}
