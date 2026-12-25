"""Core issue processing operations."""
from issue import Issue
from validator import IssueValidator, ValidationError


class IssueProcessor:
    PRIORITY_ORDER = {"Critical": 0, "High": 1, "Medium": 2, "Low": 3}

    def __init__(self, records=None):
        self.issues = []
        self._by_id = {}
        self._ids = set()

        for record in records or []:
            self.add_issue(record)

    def add_issue(self, record):
        """Validate and add one record. Duplicate IDs are rejected."""
        IssueValidator.validate(record)
        issue_id = record["id"]
        if issue_id in self._ids:
            raise ValidationError(f"Duplicate issue ID: {issue_id}")

        issue = Issue.from_dict(record)
        self.issues.append(issue)
        self._by_id[issue_id] = issue
        self._ids.add(issue_id)
        return issue

    def search_by_id(self, issue_id):
        """Find an issue by ID using the dictionary index."""
        return self._by_id.get(issue_id)

    def search_by_title(self, query):
        """Return issues whose titles contain the query (case-insensitive)."""
        if not isinstance(query, str) or not query.strip():
            return []
        query = query.casefold().strip()
        return [issue for issue in self.issues if query in issue.title.casefold()]

    def sort_issues(self, by="priority", descending=False):
        """Return a sorted copy; supported fields: priority, id, title, status."""
        if by == "priority":
            key = lambda issue: self.PRIORITY_ORDER[issue.priority]
        elif by == "id":
            key = lambda issue: issue.issue_id
        elif by == "title":
            key = lambda issue: issue.title.casefold()
        elif by == "status":
            key = lambda issue: issue.status.casefold()
        else:
            raise ValueError("Sort field must be priority, id, title, or status.")
        return sorted(self.issues, key=key, reverse=descending)

    def summary(self):
        """Return total issues and counts grouped by priority and status."""
        by_priority = {name: 0 for name in ("Critical", "High", "Medium", "Low")}
        by_status = {name: 0 for name in ("Open", "In Progress", "Resolved", "Closed")}
        for issue in self.issues:
            by_priority[issue.priority] += 1
            by_status[issue.status] += 1
        return {
            "total": len(self.issues),
            "by_priority": by_priority,
            "by_status": by_status,
        }
