import pandas as pd
from sqlalchemy import select
from config import settings
from database.session import SessionLocal
from database.models import Business

def run_agent3(state: dict) -> dict:
    df = pd.read_csv(state["csv_path"])
    batch_size = settings.DB_BATCH_SIZE
    batch_df = df.head(batch_size)

    inserted_ids = []
    session = SessionLocal()
    try:
        for _, row in batch_df.iterrows():
            # Khali email ko skip karein taake pipeline crash na ho
            if not row.get("email"):
                continue

            existing = session.execute(
                select(Business).where(Business.email == row["email"])
            ).scalar_one_or_none()

            if existing:
                if existing.is_email_sent:
                    continue  # Pehle hi email ja chuki hai
                else:
                    inserted_ids.append(existing.id)
                    continue

            # Naya record insert karein
            biz = Business(
                name=row.get("name", "Unknown"),
                niche=row.get("niche", ""),
                location=row.get("location", ""),
                address=row.get("address", ""),
                phone=row.get("phone", ""),
                website=row.get("website", ""),
                email=row.get("email", ""),
                has_website=bool(row.get("website")),
                is_email_sent=False,
            )
            session.add(biz)
            session.flush() # ID generate karne ke liye
            inserted_ids.append(biz.id)

        session.commit()

        # CSV se process kiye hue rows hata dein
        remaining_df = df.iloc[len(batch_df):]
        remaining_df.to_csv(state["csv_path"], index=False)

    finally:
        session.close()

    # Yahan asli fix hai: State ko update kar rahe hain
    state["batch_business_ids"] = inserted_ids
    state["batch_index"] = 0
    state.setdefault("log", []).append(
        f"[Agent3-DBIngestion] Ingested/Loaded {len(inserted_ids)} businesses."
    )
    return state