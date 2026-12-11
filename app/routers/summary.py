"""Эндпоинт сводки по всей библиотеке."""
from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy import func, select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth import get_current_user
from app.database import get_session
from app.models import Book, Copy, Loan
from app.schemas import SummaryOut

router = APIRouter(prefix="/api/summary", tags=["summary"])


@router.get("", response_model=SummaryOut)
async def get_summary(
    session: Annotated[AsyncSession, Depends(get_session)],
    _user: Annotated[str, Depends(get_current_user)],
) -> SummaryOut:
    """Сводка: всего выдач, активных, просроченных, топ книг."""
    # Один запрос вместо трёх: условная агрегация
    today = date.today()
    stats_stmt = text("""
        SELECT 
            COUNT(*) AS total_loans,
            COUNT(*) FILTER (WHERE returned_at IS NULL) AS active_loans,
            COUNT(*) FILTER (WHERE returned_at IS NULL AND due_at < :today) AS overdue_loans
        FROM loans
    """)
    stats = (await session.execute(stats_stmt, {"today": today})).one()
    total_loans = stats.total_loans
    active_loans = stats.active_loans
    overdue_loans = stats.overdue_loans

    # Топ-10 книг по числу выдач.
    top_stmt = (
        select(Book.id, Book.title, func.count(Loan.id).label("loan_count"))
        .join(Copy, Copy.book_id == Book.id)
        .join(Loan, Loan.copy_id == Copy.id)
        .group_by(Book.id, Book.title)
        .order_by(func.count(Loan.id).desc())
        .limit(10)
    )
    top_rows = (await session.execute(top_stmt)).all()
    top_books = [
        {"book_id": row[0], "title": row[1], "loan_count": row[2]}
        for row in top_rows
    ]

    return SummaryOut(
        total_loans=total_loans,
        active_loans=active_loans,
        overdue_loans=overdue_loans,
        top_books=top_books,
    )