from __future__ import annotations

import logging
from datetime import datetime
from uuid import uuid4

from sqlalchemy import ForeignKey, create_engine, types
from sqlalchemy.orm import (
    DeclarativeBase,
    Mapped,
    mapped_column,
    relationship,
    scoped_session,
    sessionmaker,
)
from typing_extensions import Self

logger = logging.getLogger(__name__)
engine = create_engine("sqlite:///vocab.db")
Session = scoped_session(
    sessionmaker(
        bind=engine,
        autoflush=False,
        autocommit=False,
        expire_on_commit=False,
    )
)


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "user"

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str | None] = mapped_column(types.String)
    full_name: Mapped[str | None] = mapped_column(types.String)
    timezone: Mapped[str] = mapped_column(types.String, default="Europe/Kiev")
    created_at: Mapped[datetime] = mapped_column(
        types.DateTime, default=datetime.utcnow
    )

    dictionaries: Mapped[list[Dictionary]] = relationship(
        back_populates="user", cascade="all, delete"
    )

    def __repr__(self) -> str:
        return f"User(id={self.id}, username={self.username})"

    @classmethod
    def get(cls, user_id: int) -> Self | None:
        return Session.query(cls).filter_by(id=user_id).first()

    @classmethod
    def get_or_create(
        cls, user_id: int, username: str | None = None, full_name: str | None = None
    ) -> Self:
        if user := cls.get(user_id):
            return user

        user = cls(id=user_id, username=username, full_name=full_name)
        Session.add(user)
        Session.commit()
        logger.info("Created new user: %s", user)
        return user


class Dictionary(Base):
    __tablename__ = "dictionary"

    id: Mapped[str] = mapped_column(
        types.Text(length=36), primary_key=True, default=lambda: str(uuid4())
    )
    user_id: Mapped[int] = mapped_column(ForeignKey("user.id"), nullable=False)
    name: Mapped[str] = mapped_column(
        types.String, nullable=False, default="My Dictionary"
    )
    created_at: Mapped[datetime] = mapped_column(
        types.DateTime, default=datetime.utcnow
    )

    user: Mapped[User] = relationship(back_populates="dictionaries")
    words: Mapped[list[Word]] = relationship(
        back_populates="dictionary", cascade="all, delete"
    )

    def __repr__(self) -> str:
        return f"Dictionary(id={self.id}, user={self.user_id}, name={self.name})"

    @classmethod
    def get_or_create_for_user(cls, user_id: int) -> Self:
        if dictionary := Session.query(cls).filter_by(user_id=user_id).first():
            return dictionary

        dictionary = cls(user_id=user_id)
        Session.add(dictionary)
        Session.commit()
        logger.info("Created dictionary for user %d", user_id)
        return dictionary


class Word(Base):
    __tablename__ = "word"

    id: Mapped[str] = mapped_column(
        types.Text(length=36), primary_key=True, default=lambda: str(uuid4())
    )
    dictionary_id: Mapped[str] = mapped_column(
        ForeignKey("dictionary.id"), nullable=False
    )
    term: Mapped[str] = mapped_column(types.String, nullable=False)
    definition: Mapped[str | None] = mapped_column(types.Text)
    example: Mapped[str | None] = mapped_column(types.Text)
    added_at: Mapped[datetime] = mapped_column(types.DateTime, default=datetime.utcnow)

    dictionary: Mapped[Dictionary] = relationship(back_populates="words")

    def __repr__(self) -> str:
        return f"Word(term={self.term}, dict={self.dictionary_id})"

    @classmethod
    def add_word(
        cls,
        dictionary_id: str,
        term: str,
        definition: str | None = None,
        example: str | None = None,
    ) -> Self:
        word = cls(
            dictionary_id=dictionary_id,
            term=term.strip(),
            definition=definition,
            example=example,
        )
        Session.add(word)
        Session.commit()
        logger.info("Added word '%s' to dictionary %s", term, dictionary_id)
        return word

    @classmethod
    def for_dictionary(cls, dict_id: str) -> list[Self]:
        return (
            Session.query(cls)
            .filter_by(dictionary_id=dict_id)
            .order_by(cls.added_at.desc())
            .all()
        )


def init_db():
    Base.metadata.create_all(engine)
    logger.info("Vocabulary database initialized.")
