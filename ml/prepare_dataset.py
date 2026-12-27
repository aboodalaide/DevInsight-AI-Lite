"""Generate a fully synthetic, group-split issue-category dataset."""
from pathlib import Path
import pandas as pd

TEMPLATES = {
    "Authentication": [
        "Users cannot sign in because the login page rejects valid credentials",
        "Password reset emails are not delivered to the registered inbox",
        "Accounts become locked after an incorrect sign in attempt",
        "Two factor authentication codes are rejected even when current",
        "User sessions expire immediately after successful authentication",
        "Registration rejects a password that meets the displayed security rules",
        "OAuth sign in returns an invalid state callback error",
        "Changing a password succeeds but the previous password remains active",
        "Users receive access denied after signing in with an authorized account",
        "Remember me does not keep the user signed in after closing the browser",
        "Login attempts return an invalid password error for the correct account",
        "Single sign on redirects users back to the login screen repeatedly",
        "Verification links expire before a user can activate an account",
        "Password reset tokens are accepted more than once",
        "Session cookies are missing the secure flag after authentication",
        "Multi factor enrollment cannot save a newly registered device",
        "Users are logged out when they open a second browser tab",
        "API requests with a valid bearer token return unauthorized",
        "Password policy rejects a passphrase with permitted characters",
        "Account recovery cannot find an existing username"
    ],
    "Database": [
        "The application cannot connect to the PostgreSQL database server",
        "Saving an issue fails because a foreign key constraint is violated",
        "New records disappear after restart because the transaction was not committed",
        "Database migration fails because a required column is missing",
        "Creating a record returns a duplicate primary key error",
        "Concurrent updates cause database transactions to deadlock",
        "SQLite foreign key relationships are not being enforced",
        "Database connection pool is exhausted during normal requests",
        "Queries return old values after a record has been updated",
        "Restoring a database backup fails because the dump is corrupted",
        "An insert statement fails because the issue table does not exist",
        "Database schema version is inconsistent with the migration history",
        "Foreign key deletion fails while dependent issue rows remain",
        "SQLAlchemy session reports that the transaction is already closed",
        "PostgreSQL rejects a query because the column type is incompatible",
        "Database index is missing and causes a full table scan",
        "Concurrent writes overwrite a newer database record",
        "Connection to the database times out during a transaction",
        "Unique constraint prevents two users from sharing the same username",
        "Database initialization fails when creating the category relationship"
    ],
    "User Interface": [
        "The submit button overlaps the title field on a mobile screen",
        "The dashboard displays a blank page after navigation",
        "The dropdown menu cannot be opened using keyboard controls",
        "The page columns overflow beyond the viewport on narrow screens",
        "Form validation messages are hidden beneath the page footer",
        "The search box loses keyboard focus after each character",
        "Dark theme text has insufficient contrast against the background",
        "Image thumbnails stretch and lose their original proportions",
        "Navigation links fail to respond in the Safari browser",
        "Table headings become misaligned on smaller display widths",
        "CSS styles are not applied to the issue creation page",
        "Modal dialog cannot be dismissed using the close button",
        "Form labels are not associated with their input controls",
        "Mobile navigation menu covers the page content",
        "Validation text is displayed in the wrong language direction",
        "Checkbox state is not visible when selected",
        "Page content shifts horizontally when a scrollbar appears",
        "Buttons are too small to tap on a phone screen",
        "Screen reader cannot identify the issue status selector",
        "Date field is clipped inside the responsive form"
    ],
    "Performance": [
        "The issue dashboard takes twelve seconds to load a large record list",
        "Search response latency increases when thousands of issues are stored",
        "CPU usage remains unusually high while the application is idle",
        "The browser freezes while rendering a table with many rows",
        "API response time increases sharply under concurrent user requests",
        "Memory consumption grows after repeated report generation",
        "Static image assets take too long to download on the dashboard",
        "A slow SQL query delays the issue listing page",
        "Application startup is delayed while loading model artifacts",
        "A background task blocks the web request processing thread",
        "Requests take several seconds because the server performs repeated calculations",
        "Large issue exports consume excessive memory before download",
        "CPU spikes when the classifier processes a batch of reports",
        "Database query execution becomes slower as the issue table grows",
        "Web page rendering stalls when too many cards are displayed",
        "API throughput drops when multiple users search simultaneously",
        "Application uses excessive memory after every dashboard refresh",
        "Background report generation delays interactive requests",
        "Static resources load slowly because caching is disabled",
        "Response times exceed the service target during peak traffic"
    ]
}
VARIANTS = [
    " This happens during normal use.",
    " The problem started after the latest release.",
    " The behavior can be reproduced on the test environment.",
]


def build_dataset() -> pd.DataFrame:
    rows = []
    for category, examples in TEMPLATES.items():
        for group_index, description in enumerate(examples):
            split = "train" if group_index < 12 else ("validation" if group_index < 16 else "test")
            group_id = f"{category}-{group_index + 1:02d}"
            for variant_index, suffix in enumerate(VARIANTS):
                rows.append({
                    "issue_id": f"{category[:3].upper()}-{group_index + 1:02d}-{variant_index + 1}",
                    "text": description + suffix,
                    "category": category,
                    "group_id": group_id,
                    "split": split,
                })
    return pd.DataFrame(rows)


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    output = root / "data" / "issues_labeled.csv"
    output.parent.mkdir(parents=True, exist_ok=True)
    dataset = build_dataset()
    dataset.to_csv(output, index=False)
    print(f"Wrote {len(dataset)} synthetic issue records to {output}")
    print(dataset.groupby(["split", "category"]).size().unstack(fill_value=0))
