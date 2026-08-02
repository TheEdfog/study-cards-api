from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Depends, FastAPI, File, Form, HTTPException, Query, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from study_cards.config import Settings, get_settings
from study_cards.database import create_tables, get_session
from study_cards.files import extract_upload
from study_cards.generation import build_generator
from study_cards.schemas import DeckCreate, DeckOut, DueCardOut, ProgressOut, ReviewRequest
from study_cards.service import create_deck, get_deck, list_due_cards, review_card


@asynccontextmanager
async def lifespan(_: FastAPI):
    await create_tables()
    yield


app = FastAPI(title="Study Cards API", version="0.1.0", lifespan=lifespan)
SessionDep = Annotated[AsyncSession, Depends(get_session)]
SettingsDep = Annotated[Settings, Depends(get_settings)]


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/v1/decks", response_model=DeckOut, status_code=201)
async def generate_deck(payload: DeckCreate, session: SessionDep, settings: SettingsDep):
    generator = build_generator(settings)
    return await create_deck(
        session,
        generator,
        title=payload.title,
        source=payload.source_text,
        count=payload.card_count,
    )


@app.post("/api/v1/decks/from-file", response_model=DeckOut, status_code=201)
async def generate_from_file(
    file: Annotated[UploadFile, File()],
    session: SessionDep,
    settings: SettingsDep,
    title: Annotated[str, Form(min_length=1, max_length=200)],
    card_count: Annotated[int, Form(ge=1, le=30)] = 8,
):
    source = (await extract_upload(file, max_bytes=settings.max_upload_bytes)).strip()
    if len(source) < 20:
        raise HTTPException(
            status_code=422, detail="The document contains too little extractable text"
        )
    return await create_deck(
        session, build_generator(settings), title=title, source=source, count=card_count
    )


@app.get("/api/v1/decks/{deck_id}", response_model=DeckOut)
async def read_deck(deck_id: int, session: SessionDep):
    deck = await get_deck(session, deck_id)
    if deck is None:
        raise HTTPException(status_code=404, detail="Deck not found")
    return deck


@app.get("/api/v1/decks/{deck_id}/due-cards", response_model=list[DueCardOut])
async def read_due_cards(
    deck_id: int,
    session: SessionDep,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
):
    if await get_deck(session, deck_id) is None:
        raise HTTPException(status_code=404, detail="Deck not found")
    return await list_due_cards(session, deck_id, limit=limit)


@app.post("/api/v1/cards/{card_id}/review", response_model=ProgressOut)
async def submit_review(card_id: int, payload: ReviewRequest, session: SessionDep):
    progress = await review_card(session, card_id, payload.quality)
    if progress is None:
        raise HTTPException(status_code=404, detail="Card not found")
    return progress
