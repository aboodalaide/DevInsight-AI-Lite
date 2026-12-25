"""Interactive command-line application for DevInsight AI Lite."""
from pathlib import Path

from processor import IssueProcessor
from storage import load_issues, save_issues
from validator import ValidationError

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DATA = PROJECT_ROOT / "sample-data" / "issues.json"


def print_issues(issues):
    if not issues:
        print("No issues found.")
        return
    print("\n{:<6} {:<38} {:<10} {:<14}".format("ID", "TITLE", "PRIORITY", "STATUS"))
    print("-" * 72)
    for issue in issues:
        print("{:<6} {:<38} {:<10} {:<14}".format(
            issue.issue_id, issue.title[:37], issue.priority, issue.status
        ))


def show_summary(processor):
    result = processor.summary()
    print(f"\nTotal issues: {result['total']}")
    print("\nBy priority:")
    for name, count in result["by_priority"].items():
        print(f"  {name:<10}: {count}")
    print("\nBy status:")
    for name, count in result["by_status"].items():
        print(f"  {name:<12}: {count}")


def main():
    try:
        records = load_issues(DEFAULT_DATA)
        processor = IssueProcessor(records)
    except (OSError, ValueError) as exc:
        print(f"Could not load sample data: {exc}")
        processor = IssueProcessor()

    while True:
        print("""
=== DevInsight AI Lite | Issue Processor ===
1. Display all issues
2. Search by ID
3. Search by title
4. Sort issues
5. Display summary
6. Add a new issue
7. Save issues
0. Exit
""")
        choice = input("Choose an option: ").strip()

        try:
            if choice == "1":
                print_issues(processor.issues)
            elif choice == "2":
                raw_id = input("Enter issue ID: ").strip()
                issue = processor.search_by_id(int(raw_id))
                print_issues([issue] if issue else [])
            elif choice == "3":
                query = input("Enter title keyword: ")
                print_issues(processor.search_by_title(query))
            elif choice == "4":
                field = input("Sort by (priority/id/title/status): ").strip().lower()
                direction = input("Descending? (y/n): ").strip().lower() == "y"
                print_issues(processor.sort_issues(field, direction))
            elif choice == "5":
                show_summary(processor)
            elif choice == "6":
                record = {
                    "id": int(input("ID: ").strip()),
                    "title": input("Title: ").strip(),
                    "priority": input("Priority (Low/Medium/High/Critical): ").strip(),
                    "status": input("Status (Open/In Progress/Resolved/Closed): ").strip(),
                }
                processor.add_issue(record)
                print("Issue added successfully.")
            elif choice == "7":
                save_issues(DEFAULT_DATA, processor.issues)
                print(f"Saved to {DEFAULT_DATA}")
            elif choice == "0":
                print("Goodbye.")
                break
            else:
                print("Invalid menu option. Please choose again.")
        except (ValueError, ValidationError) as exc:
            print(f"Input error: {exc}")
        except OSError as exc:
            print(f"File error: {exc}")


if __name__ == "__main__":
    main()
