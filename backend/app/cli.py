import argparse

from app.db.session import SessionLocal
from app.ingestion.sync import sync_submissions
from app.ingestion.roster import import_roster, seed_meetings


def main():
    parser = argparse.ArgumentParser(
        description="AssistAI CLI"
    )

    subparsers = parser.add_subparsers(
        dest="command",
        required=True,
    )

    subparsers.add_parser("sync")
    subparsers.add_parser("seed-meetings")
    import_roster_parser = subparsers.add_parser("import-roster")
    import_roster_parser.add_argument(
        "--file",
        required=True,
        help="Path ke file CSV roster (kolom: nim, nama)",
    )

    args = parser.parse_args()

    if args.command == "sync":
        db = SessionLocal()

        try:
            result = sync_submissions(db)

            print(f"Created: {result['created']}")
            print(f"Skipped: {result['skipped']}")

            if result["errors"]:
                print("Errors:")

                for error in result["errors"]:
                    print(f"- {error}")
        finally:
            db.close()

    elif args.command == "seed-meetings":
        db = SessionLocal()
        try:
            result = seed_meetings(db)
            print(f"Created: {result['created']}")
            print(f"Skipped: {result['skipped']}")
        finally:
            db.close()

    elif args.command == "import-roster":
        db = SessionLocal()
        try:
            result = import_roster(db, args.file)
            print(f"Created: {result['created']}")
            print(f"Skipped: {result['skipped']}")
            if result["errors"]:
                print("Errors:")
                for error in result["errors"]:
                    print(f"- {error}")
        finally:
            db.close()

if __name__ == "__main__":
    main()