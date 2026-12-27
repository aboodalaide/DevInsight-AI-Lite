"""Create or promote an administrator account interactively."""
import sys
from getpass import getpass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from devinsight_api.database import SessionLocal, init_db
from devinsight_api.models import User
from devinsight_api.security import hash_password


def main():
    init_db()
    username = input("Administrator username: ").strip().lower()
    password = getpass("Password (minimum 12 characters): ")
    confirmation = getpass("Confirm password: ")
    if len(password) < 12 or password != confirmation:
        raise SystemExit("Passwords must match and contain at least 12 characters.")
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.username == username).first()
        if user is None:
            user = User(username=username, password_hash=hash_password(password), role="Administrator")
            db.add(user)
        else:
            user.password_hash = hash_password(password)
            user.role = "Administrator"
        db.commit()
        print(f"Administrator account '{username}' is ready.")
    finally:
        db.close()


if __name__ == "__main__":
    main()
