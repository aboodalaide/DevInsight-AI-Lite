"""Validation rules and custom validation exception."""

VALID_PRIORITIES = {"Low", "Medium", "High", "Critical"}
VALID_STATUSES = {"Open", "In Progress", "Resolved", "Closed"}


class ValidationError(ValueError):
    """Raised when an issue record does not follow the project rules."""


class IssueValidator:
    @staticmethod
    def validate(record):
        if not isinstance(record, dict):
            raise ValidationError("Each issue must be a JSON object.")

        required = ("id", "title", "priority", "status")
        missing = [field for field in required if field not in record]
        if missing:
            raise ValidationError(
                "Missing required field(s): " + ", ".join(missing)
            )

        issue_id = record["id"]
        if isinstance(issue_id, bool) or not isinstance(issue_id, int) or issue_id <= 0:
            raise ValidationError("ID must be a positive integer.")

        title = record["title"]
        if not isinstance(title, str) or not title.strip():
            raise ValidationError("Title must be a non-empty string.")

        priority = record["priority"]
        if not isinstance(priority, str) or priority.strip().title() not in VALID_PRIORITIES:
            raise ValidationError(
                "Priority must be one of: " + ", ".join(sorted(VALID_PRIORITIES))
            )

        status = record["status"]
        if not isinstance(status, str) or status.strip().title() not in VALID_STATUSES:
            raise ValidationError(
                "Status must be one of: " + ", ".join(sorted(VALID_STATUSES))
            )

        return True
