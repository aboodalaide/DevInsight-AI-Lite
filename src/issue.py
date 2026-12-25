"""Data model for software issues."""
from dataclasses import dataclass, asdict


@dataclass
class Issue:
    issue_id: int
    title: str
    priority: str
    status: str

    def to_dict(self):
        """Convert an Issue object to a JSON-serializable dictionary."""
        return {
            "id": self.issue_id,
            "title": self.title,
            "priority": self.priority,
            "status": self.status,
        }

    @classmethod
    def from_dict(cls, record):
        """Create an Issue from a dictionary after validation elsewhere."""
        return cls(
            issue_id=record["id"],
            title=record["title"].strip(),
            priority=record["priority"].strip().title(),
            status=record["status"].strip().title(),
        )
