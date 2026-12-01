"""Application service for audio book conversion."""

import re

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from common.audio_converter.audio_converter import start_audio_converter
from common.audio_converter.state import ChapterConfig
from utils.schema.Ctx import UserModel

from .model import Book, Chapter
from .schemas import CreateAudioBookSchema

_CONTROL_CHARS = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")


class ConverterService:
    """Coordinates database work and the audio conversion workflow."""

    async def create_audio_book(
        self,
        chapters: list[ChapterConfig],
        language: str,
        storytelling_style: str,
        pacing: str,
    ) -> None:
        await start_audio_converter(
            chapters=chapters,
            language=language,
            storytelling_style=storytelling_style,
            pacing=pacing,
        )

    async def save_audio_book(
        self,
        form_data: CreateAudioBookSchema,
        user: UserModel,
        chapters: list[ChapterConfig],
        db: AsyncSession,
    ) -> Book:
        book_query = select(Book).where(
            Book.name == form_data.file.filename, Book.user_id == user.id
        )
        if (await db.execute(book_query)).scalars().first():
            raise HTTPException(
                status_code=409,
                detail="You have already uploaded a book with this name.",
            )

        book = Book(
            pacing=form_data.pacing,
            style=form_data.style,
            language=form_data.language,
            name=form_data.file.filename or "Untitled Book",
            user_id=user.id,
            total_chapters=len(chapters),
            chapters=[],
        )
        db.add(book)
        await db.commit()
        await db.refresh(book)
        return book

    async def save_chapters_to_db(
        self,
        chapters: list[ChapterConfig],
        book: Book,
        db: AsyncSession,
    ) -> list[Chapter]:
        local_chapters = [
            Chapter(
                title=self.clean(chapter["title"]),
                content=self.clean(chapter["content"]),
                user_id=book.user_id,
                book_id=book.id,
                chapter_index=index,
                book=book,
            )
            for index, chapter in enumerate(chapters)
        ]
        db.add_all(local_chapters)
        await db.commit()
        return local_chapters

    async def get_book_from_db(
        self, book_id: int, user: UserModel, db: AsyncSession
    ) -> Book | None:
        result = await db.execute(
            select(Book)
            .where(Book.user_id == user.id, Book.id == book_id)
            .options(selectinload(Book.chapters))
        )
        return result.scalar_one_or_none()

    @staticmethod
    def clean(text: str) -> str:
        text = text.replace("\xad", "")
        return _CONTROL_CHARS.sub("", text)
