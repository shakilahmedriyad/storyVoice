"""HTTP routes for the audio book converter."""

from typing import Annotated

from fastapi import APIRouter, Depends, Form, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from common.chapter_separator.chapter_extractor import extract_chapters
from db.database import get_db
from utils.get_user import get_user
from utils.schema.Ctx import Ctx

from .schemas import CreateAudioBookSchema, StartAudioBookSchema
from .service import ConverterService


class ConverterRouter:
    """Owns the converter routes and their service dependency."""

    def __init__(self, service: ConverterService | None = None) -> None:
        self.service = service or ConverterService()
        self.router = APIRouter(prefix="/converter", tags=["Audio Book Converter"])
        self.router.add_api_route(
            "/{book_id}", self.get_audio_book, methods=["GET"]
        )
        self.router.add_api_route("/", self.create_audio_book, methods=["POST"])
        self.router.add_api_route("/start", self.start_audio_book, methods=["POST"])

    async def get_audio_book(
        self,
        book_id: int,
        ctx: Ctx = Depends(get_user),
        db: AsyncSession = Depends(get_db),
    ):
        book = await self.service.get_book_from_db(book_id, ctx.user, db)
        if not book:
            raise HTTPException(status_code=404, detail="Book not found.")
        return {
            "message": "success",
            "code": 200,
            "data": {
                "book_name": book.name,
                "book_id": book.id,
                "total_chapters": len(book.chapters),
                "storytelling_style": book.style,
                "pacing": book.pacing,
                "chapters": [{"title": c.title, "id": c.id} for c in book.chapters],
            },
        }

    async def create_audio_book(
        self,
        form_data: Annotated[CreateAudioBookSchema, Form()],
        ctx: Ctx = Depends(get_user),
        db: AsyncSession = Depends(get_db),
    ):
        chapters = await extract_chapters(form_data.file)
        if not chapters:
            raise HTTPException(
                status_code=422,
                detail="Could not find a table of contents or chapters in this book.",
            )
        book = await self.service.save_audio_book(form_data, ctx.user, chapters, db)
        chapters = await self.service.save_chapters_to_db(chapters, book, db)
        return {
            "message": "success",
            "code": 200,
            "data": {
                "book_name": form_data.file.filename,
                "book_id": book.id,
                "total_chapters": len(chapters),
                "language": form_data.language,
                "storytelling_style": form_data.style,
                "pacing": form_data.pacing,
                "chapters": [{"title": c.title, "id": c.id} for c in chapters],
            },
        }

    async def start_audio_book(
        self,
        payload: StartAudioBookSchema,
        ctx: Ctx = Depends(get_user),
        db: AsyncSession = Depends(get_db),
    ):
        book = await self.service.get_book_from_db(payload.book_id, ctx.user, db)
        chapters = [{"title": c.title, "content": c.content} for c in book.chapters if c.id in payload.selected_chapters]
        await self.service.create_audio_book(chapters, book.style, book.pacing, book.language)
        if not book:
            raise HTTPException(status_code=404, detail="Book not found.")
        return {
            "message": "Audio book creation started successfully.",
            "code": 200,
            "data": {"book_id": book.id},
        }


converter_router = ConverterRouter()
router = converter_router.router
