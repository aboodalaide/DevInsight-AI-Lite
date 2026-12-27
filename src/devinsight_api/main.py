"""FastAPI CRUD endpoints for persistent DevInsight issues."""
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException, Query, Request, Response, status
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from .database import get_db, init_db
from .models import Issue
from .schemas import IssueCreate, IssueRead, IssueUpdate


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="DevInsight AI Lite",
    description="Issue-management web application and REST API built for Field Training.",
    version="0.4.0",
    lifespan=lifespan,
)

_PACKAGE_DIR = Path(__file__).resolve().parent
app.mount("/static", StaticFiles(directory=_PACKAGE_DIR / "static"), name="static")
templates = Jinja2Templates(directory=str(_PACKAGE_DIR / "templates"))
PRIORITIES = ["Critical", "High", "Medium", "Low"]
STATUSES = ["Open", "In Progress", "Resolved", "Closed"]


@app.get("/", include_in_schema=False)
def issue_dashboard(
    request: Request,
    q: str = Query(default="", max_length=200),
    status_filter: str = Query(default="", alias="status"),
    priority: str = Query(default=""),
    db: Session = Depends(get_db),
):
    statement = select(Issue).order_by(Issue.id.desc())
    if q.strip():
        term = f"%{q.strip()}%"
        statement = statement.where((Issue.title.ilike(term)) | (Issue.description.ilike(term)))
    if status_filter in STATUSES:
        statement = statement.where(Issue.status == status_filter)
    if priority in PRIORITIES:
        statement = statement.where(Issue.priority == priority)
    issues = list(db.scalars(statement).all())
    return templates.TemplateResponse(request=request, name="issues.html", context={
        "issues": issues, "q": q, "status": status_filter, "priority": priority,
        "statuses": STATUSES, "priorities": PRIORITIES, "notice": None,
    })


@app.get("/issues/new", include_in_schema=False)
def new_issue_page(request: Request):
    return templates.TemplateResponse(request=request, name="issue_form.html", context={
        "issue": None, "statuses": STATUSES, "priorities": PRIORITIES, "notice": None,
    })


@app.get("/issues/{issue_id}/view", include_in_schema=False)
def issue_detail_page(issue_id: int, request: Request, db: Session = Depends(get_db)):
    issue = db.get(Issue, issue_id)
    if issue is None:
        raise HTTPException(status_code=404, detail="Issue not found.")
    return templates.TemplateResponse(request=request, name="issue_detail.html", context={
        "issue": issue, "notice": None,
    })


@app.get("/issues/{issue_id}/edit", include_in_schema=False)
def edit_issue_page(issue_id: int, request: Request, db: Session = Depends(get_db)):
    issue = db.get(Issue, issue_id)
    if issue is None:
        raise HTTPException(status_code=404, detail="Issue not found.")
    return templates.TemplateResponse(request=request, name="issue_form.html", context={
        "issue": issue, "statuses": STATUSES, "priorities": PRIORITIES, "notice": None,
    })


def _commit_or_rollback(db: Session) -> None:
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=400, detail="A referenced user or category does not exist, or a database constraint was violated.") from exc
    except SQLAlchemyError as exc:
        db.rollback()
        raise HTTPException(status_code=500, detail="The database operation could not be completed.") from exc


@app.get("/health", tags=["system"])
def health_check() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/issues", response_model=IssueRead, status_code=status.HTTP_201_CREATED, tags=["issues"])
def create_issue(payload: IssueCreate, db: Session = Depends(get_db)) -> Issue:
    issue = Issue(**payload.model_dump())
    db.add(issue)
    _commit_or_rollback(db)
    db.refresh(issue)
    return issue


@app.get("/issues", response_model=list[IssueRead], tags=["issues"])
def list_issues(
    status_filter: str | None = Query(default=None, alias="status"),
    priority: str | None = None,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=200),
    db: Session = Depends(get_db),
) -> list[Issue]:
    statement = select(Issue)
    if status_filter is not None:
        if status_filter not in {"Open", "In Progress", "Resolved", "Closed"}:
            raise HTTPException(status_code=422, detail="Invalid status filter.")
        statement = statement.where(Issue.status == status_filter)
    if priority is not None:
        if priority not in {"Low", "Medium", "High", "Critical"}:
            raise HTTPException(status_code=422, detail="Invalid priority filter.")
        statement = statement.where(Issue.priority == priority)
    statement = statement.order_by(Issue.id).offset(skip).limit(limit)
    return list(db.scalars(statement).all())


@app.get("/issues/{issue_id}", response_model=IssueRead, tags=["issues"])
def get_issue(issue_id: int, db: Session = Depends(get_db)) -> Issue:
    issue = db.get(Issue, issue_id)
    if issue is None:
        raise HTTPException(status_code=404, detail="Issue not found.")
    return issue


@app.put("/issues/{issue_id}", response_model=IssueRead, tags=["issues"])
def update_issue(issue_id: int, payload: IssueUpdate, db: Session = Depends(get_db)) -> Issue:
    issue = db.get(Issue, issue_id)
    if issue is None:
        raise HTTPException(status_code=404, detail="Issue not found.")
    for field, value in payload.model_dump().items():
        setattr(issue, field, value)
    _commit_or_rollback(db)
    db.refresh(issue)
    return issue


@app.delete("/issues/{issue_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["issues"])
def delete_issue(issue_id: int, db: Session = Depends(get_db)) -> Response:
    issue = db.get(Issue, issue_id)
    if issue is None:
        raise HTTPException(status_code=404, detail="Issue not found.")
    db.delete(issue)
    _commit_or_rollback(db)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
