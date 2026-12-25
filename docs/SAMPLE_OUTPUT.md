# Sample Input and Output

The default input is `sample-data/issues.json` (five fictional records).

## Display all issues

```text
ID     TITLE                                  PRIORITY   STATUS
------------------------------------------------------------------------
1001   Login page returns an error            High       Open
1002   Dashboard loads slowly                 Medium     In Progress
1003   Database connection fails              Critical   Open
1004   Incorrect button color                 Low        Closed
1005   Password reset email not sent           High       Resolved
```

## Search by title

Input: `password`

```text
1005   Password reset email not sent           High       Resolved
```

## Summary

```text
Total issues: 5

By priority:
  Critical  : 1
  High      : 2
  Medium    : 1
  Low       : 1

By status:
  Open        : 2
  In Progress : 1
  Resolved    : 1
  Closed      : 1
```

## Invalid input examples

| Case | Example | Expected result |
|---|---|---|
| Empty list | `[]` | Loads successfully; summary total is 0 |
| Missing title | `{"id": 9, "priority": "High", "status": "Open"}` | Rejected: missing title |
| Repeated ID | Add an issue with an ID already in use | Rejected: duplicate ID |
| Invalid priority | `"priority": "Urgent"` | Rejected: priority is not allowed |
| Blank title | `"title": "   "` | Rejected: title cannot be empty |
