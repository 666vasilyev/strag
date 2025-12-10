from fastapi import Depends
from sqlalchemy.orm import Session
from app.infrastructure.db.engine import SessionLocal
from app.infrastructure.repositories.comment import CommentRepositorySQLAlchemy
from app.infrastructure.repositories.post import PostRepositorySQLAlchemy
from app.infrastructure.repositories.account import AccountRepositorySQLAlchemy


def get_db() -> Session:
    with SessionLocal() as session:
        yield session


def get_comment_repo(session: Session = Depends(get_db)) -> CommentRepositorySQLAlchemy:
    return CommentRepositorySQLAlchemy(session)


def get_post_repo(session: Session = Depends(get_db)) -> PostRepositorySQLAlchemy:
    return PostRepositorySQLAlchemy(session)


def get_vk_account_repo(session: Session = Depends(get_db)) -> AccountRepositorySQLAlchemy:
    return AccountRepositorySQLAlchemy(session)