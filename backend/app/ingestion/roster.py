import csv
from sqlalchemy.orm import Session
from app.db.models import Meeting, Student


def seed_meetings(db: Session, total: int = 14) -> dict:
    created = 0
    skipped = 0
    for number in range(1, total + 1):
        existing = db.query(Meeting).filter(Meeting.number == number).first()
        if existing:
            skipped += 1
            continue
        db.add(Meeting(number=number, name=f"Pertemuan {number}"))
        created += 1
    db.commit()
    return {"created": created, "skipped": skipped}


def import_roster(db: Session, csv_path: str) -> dict: #cek ke db
    created = 0
    skipped = 0
    errors = []

    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        if not {"nim", "nama"}.issubset(set(reader.fieldnames or [])):
            errors.append(f"CSV harus punya kolom nim dan nama. Ditemukan: {reader.fieldnames}")
            return {"created": 0, "skipped": 0, "errors": errors}

        for i, row in enumerate(reader, start=2):
            nim = (row.get("nim") or "").strip()
            nama = (row.get("nama") or "").strip()
            if not nim or not nama:
                errors.append(f"Baris {i}: nim/nama kosong, dilewati")
                continue
            if db.query(Student).filter(Student.nim == nim).first():
                skipped += 1
                continue
            db.add(Student(nim=nim, name=nama))
            created += 1

    db.commit()
    return {"created": created, "skipped": skipped, "errors": errors}