from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import (
    Meeting,
    Student,
    Submission,
    SubmissionFile,
)
from app.ingestion.sheets_client import read_all_rows


def sync_submissions(db: Session) -> dict:
    rows = read_all_rows()

    if not rows:
        return {
            "created": 0,
            "skipped": 0,
            "errors": [],
        }

    headers = rows[0]
    data_rows = rows[1:]

    header_index = {
        header.strip(): index
        for index, header in enumerate(headers)
    }

    required_headers = [
        "Nama Lengkap",
        "NIM",
        "Pertemuan",
    ]

    for header in required_headers:
        if header not in header_index:
            raise ValueError(
                f"Kolom '{header}' tidak ditemukan di Google Sheets"
            )

    file_header = (
        "Kumpulkan laporan dengan format nama file "
        "NIM_Pertemuan_E2 (24060123140165_1_E2)"
    )

    if file_header not in header_index:
        raise ValueError(
            f"Kolom file '{file_header}' tidak ditemukan"
        )

    created = 0
    skipped = 0
    errors = []

    for row_number, row in enumerate(data_rows, start=2):
        try:
            def get_value(header: str) -> str:
                index = header_index[header]

                if index >= len(row):
                    return ""

                return row[index].strip()

            name = get_value("Nama Lengkap")
            nim = get_value("NIM")
            meeting_value = get_value("Pertemuan")
            file_value = get_value(file_header)

            if not nim or not meeting_value:
                skipped += 1
                continue

            student = db.scalar(
                select(Student).where(Student.nim == nim)
            )

            if not student:
                errors.append(
                    f"Baris {row_number}: NIM {nim} tidak ditemukan"
                )
                continue

            try:
                meeting_number = int(meeting_value)
            except ValueError:
                meeting_number = int(
                    meeting_value.lower()
                    .replace("pertemuan", "")
                    .strip()
                )

            meeting = db.scalar(
                select(Meeting).where(
                    Meeting.number == meeting_number
                )
            )

            if not meeting:
                errors.append(
                    f"Baris {row_number}: "
                    f"Pertemuan {meeting_number} tidak ditemukan"
                )
                continue

            existing = db.scalar(
                select(Submission).where(
                    Submission.student_id == student.id,
                    Submission.meeting_id == meeting.id,
                )
            )

            if existing:
                skipped += 1
                continue

            submission = Submission(
                student_id=student.id,
                meeting_id=meeting.id,
                submitted_at=datetime.now(),
                status="pending",
            )

            db.add(submission)
            db.flush()

            if file_value:
                submission_file = SubmissionFile(
                    submission_id=submission.id,
                    filename=file_value,
                )

                db.add(submission_file)

            created += 1

        except Exception as exc:
            errors.append(
                f"Baris {row_number}: {exc}"
            )

    db.commit()

    return {
        "created": created,
        "skipped": skipped,
        "errors": errors,
    }