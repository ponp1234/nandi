"""Password and database-backed session helpers (standard library only)."""
import hashlib
import hmac
import secrets
from datetime import datetime, timedelta

from fastapi import Depends, HTTPException, Request
from sqlalchemy.orm import Session

from database import get_db
from app.models import User, UserSession


def hash_password(password: str) -> str:
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), 210_000)
    return f"pbkdf2_sha256${salt}${digest.hex()}"


def verify_password(password: str, encoded: str) -> bool:
    try:
        algorithm, salt, digest = encoded.split("$", 2)
        if algorithm != "pbkdf2_sha256":
            return False
        candidate = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), 210_000)
        return hmac.compare_digest(candidate.hex(), digest)
    except (ValueError, TypeError):
        return False


def create_session(db: Session, user: User, hours: int = 8) -> str:
    token = secrets.token_urlsafe(32)
    db.add(UserSession(token=token, user_id=user.id, expires_at=datetime.utcnow() + timedelta(hours=hours)))
    db.commit()
    return token


def current_user(request: Request, db: Session = Depends(get_db)) -> User:
    token = request.cookies.get("session_token") or request.headers.get("X-Session-Token")
    session = db.query(UserSession).filter(UserSession.token == token).first() if token else None
    if not session or session.expires_at < datetime.utcnow() or not session.user.is_active:
        if session:
            db.delete(session)
            db.commit()
        raise HTTPException(status_code=401, detail="Authentication required")
    return session.user


def require_admin(user: User = Depends(current_user)) -> User:
    if user.role != "admin":
        raise HTTPException(status_code=403, detail="Administrator access required")
    return user
