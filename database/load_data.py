import csv
from pathlib import Path

from database.database import AIRequest, SessionLocal, create_tables

BASE_DIR = Path(__file__).resolve().parent.parent
CSV_FILE = BASE_DIR / "data" / "dummy_requests.csv"


def load_data():
    create_tables()
    db = SessionLocal()
    imported = 0

    try:
        existing_ids = {r[0] for r in db.query(AIRequest.request_id).all()}

        with open(CSV_FILE, "r", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                if row["request_id"] in existing_ids:
                    continue

                db.add(
                    AIRequest(
                        request_id=row["request_id"],
                        timestamp=row["timestamp"],
                        model=row["model"],
                        user_prompt=row["user_prompt"],
                        response=row["response"],
                        latency_ms=int(row["latency_ms"]),
                        input_tokens=int(row["input_tokens"]),
                        output_tokens=int(row["output_tokens"]),
                        total_tokens=int(row["total_tokens"]),
                        cost=float(row["cost"]),
                        success=row["success"].strip().lower() == "true",
                        status=row["status"],
                    )
                )
                imported += 1

        db.commit()
        print(f"Records imported: {imported}")
    finally:
        db.close()


if __name__ == "__main__":
    load_data()