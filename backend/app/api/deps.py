from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from backend.app.core.security import decode_token
from backend.app.db.session import get_db
from backend.app.models.user import User

bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    db: Session = Depends(get_db),
    creds: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
) -> User:
    # If no credentials, return a default guest user for easy access
    if not creds or not creds.credentials:
        user = db.query(User).filter(User.email == "guest@genelens.com").first()
        if not user:
            user = User(email="guest@genelens.com", hashed_password="hashed_dummy_password")
            db.add(user)
            db.commit()
            db.refresh(user)
        return user

    try:
        payload = decode_token(creds.credentials)
    except ValueError:
        # Fallback to guest even on invalid token for seamless "No Login" experience
        return db.query(User).filter(User.email == "guest@genelens.com").first()

    subject = payload.get("sub")
    if not subject:
        return db.query(User).filter(User.email == "guest@genelens.com").first()

    user = db.query(User).filter(User.email == subject).first()
    if not user:
        return db.query(User).filter(User.email == "guest@genelens.com").first()
    return user

