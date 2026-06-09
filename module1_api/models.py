# module1_api/models.py
"""SQLAlchemy ORM model for the Book entity."""

from datetime import date, datetime

from sqlalchemy import Date, DateTime, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from module1_api.database import Base

TITLE_MAX_LENGTH = 255
AUTHOR_MAX_LENGTH = 255


class Book(Base):
    """Represents a book stored in the virtual library."""

    __tablename__ = "books"

    id: Mapped[int] = mapped_column(primary_key=True, index=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(TITLE_MAX_LENGTH), nullable=False, index=True)
    author: Mapped[str] = mapped_column(String(AUTHOR_MAX_LENGTH), nullable=False, index=True)
    publication_date: Mapped[date] = mapped_column(Date, nullable=False)
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    def __repr__(self) -> str:
        return f"<Book id={self.id} title={self.title!r}>"
