from __future__ import annotations

from io import BytesIO

from docx import Document
from fastapi import HTTPException, UploadFile, status
from pypdf import PdfReader


async def extract_upload(file: UploadFile, *, max_bytes: int) -> str:
    payload = await file.read(max_bytes + 1)
    if len(payload) > max_bytes:
        raise HTTPException(
            status_code=status.HTTP_413_CONTENT_TOO_LARGE, detail="File is too large"
        )

    filename = file.filename or ""
    suffix = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    try:
        if suffix == "pdf":
            return "\n".join(
                page.extract_text() or "" for page in PdfReader(BytesIO(payload)).pages
            )
        if suffix == "docx":
            document = Document(BytesIO(payload))
            return "\n".join(paragraph.text for paragraph in document.paragraphs)
    except Exception as error:
        raise HTTPException(status_code=422, detail="The document could not be parsed") from error
    raise HTTPException(status_code=415, detail="Only PDF and DOCX files are supported")
