import argparse

from app.db.session import SessionLocal
from app.ingestion.sync import sync_submissions


def main():
    parser = argparse.ArgumentParser(
        description="AssistAI CLI"
    )

    subparsers = parser.add_subparsers(
        dest="command",
        required=True,
    )

    subparsers.add_parser("sync")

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


if __name__ == "__main__":
    main()