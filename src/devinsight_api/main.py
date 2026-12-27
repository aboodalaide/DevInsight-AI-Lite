"""FastAPI web application, secure issue CRUD and AI-assisted suggestions."""
from contextlib import asynccontextmanager
import logging
import os
from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException, Query, Request, Response, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy import func, select, text
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from ml.inference import predict_issue_category
from ml.similarity import find_similar_issues
from .database import get_db, init_db
from .models import Issue, User
from .schemas import (
    ClassificationSuggestion, DuplicateSuggestions, IssueCreate, IssueRead,
    IssueStatusUpdate, IssueTextInput, IssueUpdate, TokenResponse, UserLogin, UserRead, UserRegister, UserRoleUpdate,
)
from .security import TOKEN_TTL_SECONDS, create_access_token, decode_access_token, hash_password, verify_password

logging.basicConfig(level=getattr(logging, os.getenv("LOG_LEVEL", "INFO").upper(), logging.INFO))
logger = logging.getLogger("devinsight")


@asynccontextmanager
async def lifespan(_app: FastAPI):
    logger.info("Starting DevInsight AI Lite")
    try:
        init_db()
        logger.info("Database schema is ready")
    except Exception as exc:
        logger.error("Application startup failed during database initialization (%s)", type(exc).__name__)
        raise
    yield
    logger.info("Stopping DevInsight AI Lite")


app = FastAPI(
    title="DevInsight AI Lite",
    description="Issue management with secure workflows, category inference and duplicate suggestions.",
    version="0.6.0",
    lifespan=lifespan,
)

_PACKAGE_DIR = Path(__file__).resolve().parent
app.mount("/static", StaticFiles(directory=_PACKAGE_DIR / "static"), name="static")
templates = Jinja2Templates(directory=str(_PACKAGE_DIR / "templates"))
PRIORITIES = ["Critical", "High", "Medium", "Low"]
STATUSES = ["Open", "In Progress", "Resolved", "Closed"]
bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme), db: Session = Depends(get_db)) -> User:
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(status_code=401, detail="Authentication is required.", headers={"WWW-Authenticate": "Bearer"})
    try:
        payload = decode_access_token(credentials.credentials)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired access token.",
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc
    user = db.scalar(select(User).where(User.username == payload.get("sub")))
    if user is None:
        raise HTTPException(status_code=401, detail="User account is no longer available.")
    return user


def require_roles(*allowed_roles: str):
    def role_dependency(user: User = Depends(get_current_user)) -> User:
        if user.role not in allowed_roles:
            raise HTTPException(status_code=403, detail="Your role is not allowed to perform this action.")
        return user
    return role_dependency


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
    stats = _issue_stats(db)
    return templates.TemplateResponse(request=request, name="issues.html", context={
        "issues": issues, "q": q, "status": status_filter, "priority": priority,
        "statuses": STATUSES, "priorities": PRIORITIES, "stats": stats, "notice": None,
    })


@app.get("/login", include_in_schema=False)
def login_page(request: Request):
    return templates.TemplateResponse(request=request, name="login.html", context={"notice": None})


@app.get("/register", include_in_schema=False)
def register_page(request: Request):
    return templates.TemplateResponse(request=request, name="register.html", context={"notice": None})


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
        logger.warning("Database integrity constraint rejected a write")
        raise HTTPException(status_code=400, detail="A referenced user or category does not exist, or a database constraint was violated.") from exc
    except SQLAlchemyError as exc:
        db.rollback()
        logger.error("Unexpected database write failure (%s)", type(exc).__name__)
        raise HTTPException(status_code=500, detail="The database operation could not be completed.") from exc


@app.post("/auth/register", response_model=UserRead, status_code=status.HTTP_201_CREATED, tags=["authentication"])
def register_user(payload: UserRegister, db: Session = Depends(get_db)) -> User:
    username = payload.username.strip().lower()
    existing = db.scalar(select(User).where(User.username == username))
    if existing is not None:
        raise HTTPException(status_code=409, detail="Username is already registered.")
    user = User(username=username, password_hash=hash_password(payload.password), role="Reporter")
    db.add(user)
    _commit_or_rollback(db)
    db.refresh(user)
    return user


@app.post("/auth/login", response_model=TokenResponse, tags=["authentication"])
def login_user(payload: UserLogin, db: Session = Depends(get_db)) -> TokenResponse:
    username = payload.username.strip().lower()
    user = db.scalar(select(User).where(User.username == username))
    if user is None or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Incorrect username or password.", headers={"WWW-Authenticate": "Bearer"})
    return TokenResponse(
        access_token=create_access_token(user.username, user.role),
        expires_in=TOKEN_TTL_SECONDS,
    )


@app.get("/auth/me", response_model=UserRead, tags=["authentication"])
def current_user_profile(user: User = Depends(get_current_user)) -> User:
    return user



def _issue_stats(db: Session) -> dict:
    by_priority = {name: 0 for name in PRIORITIES}
    by_status = {name: 0 for name in STATUSES}
    for name, count in db.execute(select(Issue.priority, func.count()).group_by(Issue.priority)).all():
        by_priority[name] = count
    for name, count in db.execute(select(Issue.status, func.count()).group_by(Issue.status)).all():
        by_status[name] = count
    total = db.scalar(select(func.count(Issue.id))) or 0
    return {"total": total, "by_priority": by_priority, "by_status": by_status}


@app.get("/health", tags=["system"])
def health_check(db: Session = Depends(get_db)) -> dict[str, str]:
    try:
        db.execute(text("SELECT 1"))
    except SQLAlchemyError as exc:
        logger.error("Health check failed: database is unavailable (%s)", type(exc).__name__)
        raise HTTPException(status_code=503, detail="Database is unavailable.") from exc
    return {"status": "ok", "database": "connected"}



@app.get("/stats", tags=["issues"])
def issue_statistics(db: Session = Depends(get_db)) -> dict:
    return _issue_stats(db)


@app.get("/users/assignable", response_model=list[UserRead], tags=["users"])
def list_assignable_developers(
    db: Session = Depends(get_db),
    _current_user: User = Depends(require_roles("Developer", "Administrator")),
) -> list[User]:
    return list(db.scalars(select(User).where(User.role == "Developer").order_by(User.username)).all())


@app.get("/admin/users", response_model=list[UserRead], tags=["administration"])
def list_users(
    db: Session = Depends(get_db),
    _current_user: User = Depends(require_roles("Administrator")),
) -> list[User]:
    return list(db.scalars(select(User).order_by(User.username)).all())


@app.patch("/admin/users/{user_id}/role", response_model=UserRead, tags=["administration"])
def update_user_role(
    user_id: int,
    payload: UserRoleUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("Administrator")),
) -> User:
    target = db.get(User, user_id)
    if target is None:
        raise HTTPException(status_code=404, detail="User not found.")
    if target.id == current_user.id and payload.role != "Administrator":
        raise HTTPException(status_code=400, detail="An administrator cannot remove their own administrator role.")
    if target.role == "Administrator" and payload.role != "Administrator":
        admin_count = db.scalar(select(func.count(User.id)).where(User.role == "Administrator")) or 0
        if admin_count <= 1:
            raise HTTPException(status_code=409, detail="The last administrator role cannot be removed.")
    target.role = payload.role
    _commit_or_rollback(db)
    db.refresh(target)
    return target


@app.post("/issues", response_model=IssueRead, status_code=status.HTTP_201_CREATED, tags=["issues"])
def create_issue(
    payload: IssueCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("Reporter", "Developer", "Administrator")),
) -> Issue:
    if current_user.role == "Reporter" and (payload.assignee_id is not None or payload.category_id is not None):
        raise HTTPException(status_code=403, detail="Reporters cannot assign issues or set categories.")
    issue = Issue(**payload.model_dump(), reporter_id=current_user.id)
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
        if status_filter not in set(STATUSES):
            raise HTTPException(status_code=422, detail="Invalid status filter.")
        statement = statement.where(Issue.status == status_filter)
    if priority is not None:
        if priority not in set(PRIORITIES):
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
def update_issue(
    issue_id: int,
    payload: IssueUpdate,
    db: Session = Depends(get_db),
    _current_user: User = Depends(require_roles("Developer", "Administrator")),
) -> Issue:
    issue = db.get(Issue, issue_id)
    if issue is None:
        raise HTTPException(status_code=404, detail="Issue not found.")
    for field, value in payload.model_dump().items():
        setattr(issue, field, value)
    _commit_or_rollback(db)
    db.refresh(issue)
    return issue



@app.patch("/issues/{issue_id}/status", response_model=IssueRead, tags=["issues"])
def update_issue_status(
    issue_id: int,
    payload: IssueStatusUpdate,
    db: Session = Depends(get_db),
    _current_user: User = Depends(require_roles("Developer", "Administrator")),
) -> Issue:
    issue = db.get(Issue, issue_id)
    if issue is None:
        raise HTTPException(status_code=404, detail="Issue not found.")
    issue.status = payload.status
    _commit_or_rollback(db)
    db.refresh(issue)
    return issue


@app.delete("/issues/{issue_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["issues"])
def delete_issue(
    issue_id: int,
    db: Session = Depends(get_db),
    _current_user: User = Depends(require_roles("Administrator")),
) -> Response:
    issue = db.get(Issue, issue_id)
    if issue is None:
        raise HTTPException(status_code=404, detail="Issue not found.")
    db.delete(issue)
    _commit_or_rollback(db)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@app.post("/ml/classify", response_model=ClassificationSuggestion, tags=["machine learning"])
def classify_text(
    payload: IssueTextInput,
    _current_user: User = Depends(get_current_user),
) -> dict:
    try:
        return predict_issue_category(payload.text)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=503, detail="The classification model is not available. Contact the administrator.") from exc
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@app.post("/issues/{issue_id}/classification", response_model=ClassificationSuggestion, tags=["machine learning"])
def classify_existing_issue(
    issue_id: int,
    db: Session = Depends(get_db),
    _current_user: User = Depends(get_current_user),
) -> dict:
    issue = db.get(Issue, issue_id)
    if issue is None:
        raise HTTPException(status_code=404, detail="Issue not found.")
    try:
        return predict_issue_category(f"{issue.title}. {issue.description}")
    except FileNotFoundError as exc:
        raise HTTPException(status_code=503, detail="The classification model is not available.") from exc


@app.get("/issues/{issue_id}/duplicates", response_model=DuplicateSuggestions, tags=["machine learning"])
def duplicate_suggestions(
    issue_id: int,
    threshold: float = Query(default=0.15, ge=0.0, le=1.0),
    limit: int = Query(default=5, ge=1, le=20),
    db: Session = Depends(get_db),
    _current_user: User = Depends(get_current_user),
) -> dict:
    issue = db.get(Issue, issue_id)
    if issue is None:
        raise HTTPException(status_code=404, detail="Issue not found.")
    candidates = list(db.scalars(select(Issue).where(Issue.id != issue_id)).all())
    matches = find_similar_issues(issue, candidates, threshold=threshold, limit=limit)
    return {"issue_id": issue_id, "matches": matches, "advisory": True}
