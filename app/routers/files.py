"""Эндпоинт для скачивания обложек и сканов из MinIO."""
import asyncio
import io
import os
from fastapi import APIRouter, Depends, HTTPException, Response
from minio import Minio
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Annotated

from app.auth import get_current_user
from app.database import get_session

# Подключение к MinIO
client = Minio(
    "127.0.0.1:9000",
    access_key="minioadmin",
    secret_key="minioadmin",
    secure=False
)
BUCKET = "anastasia-gorokhova-covers"

router = APIRouter(prefix="/api/books", tags=["files"])

def _read_from_minio(key: str) -> bytes:
    """Синхронное чтение из MinIO (вызывается через asyncio.to_thread)."""
    resp = client.get_object(BUCKET, key)
    try:
        return resp.read()
    finally:
        resp.close()
        resp.release_conn()

@router.get("/{book_id}/files/{kind}")
async def get_file(
    book_id: int, 
    kind: str,
    session: Annotated[AsyncSession, Depends(get_session)],
    _user: Annotated[str, Depends(get_current_user)],
):
    """Возвращает файл (обложку или скан) из MinIO."""
    row = (await session.execute(
        text("SELECT object_key FROM book_files WHERE book_id=:b AND kind=:k"),
        {"b": book_id, "k": kind}
    )).first()
    
    if row is None or row.object_key is None:
        raise HTTPException(404, "Файл не найден")
    
    # Клиент MinIO синхронный, поэтому вызываем его в отдельном потоке
    data = await asyncio.to_thread(_read_from_minio, row.object_key)
    
    return Response(content=data, media_type="image/jpeg")