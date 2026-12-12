import logging
import os

from fastapi import FastAPI

from app.routers import auth as auth_router
from app.routers import books as books_router
from app.routers import loans as loans_router
from app.routers import pages as pages_router
from app.routers import readers as readers_router
from app.routers import summary as summary_router
from app.routers import files as files_router

# Включаем журнал SQL, если задана переменная окружения SQL_LOG=1
if os.getenv("SQL_LOG") == "1":
    logging.basicConfig(
        filename="sql.log", 
        filemode="w",
        level=logging.WARNING, 
        format="SQLQ|%(message)s"
    )
    logging.getLogger("sqlalchemy.engine").setLevel(logging.INFO)

app = FastAPI(
    title="Library Service",
    description="Учебный сервис выдачи книг. Курсовая по дисциплине "
                "«Оптимизация клиент-серверных приложений».",
    version="0.1.0",
)

# Middleware для маркировки запросов в журнале
if os.getenv("SQL_LOG") == "1":
    @app.middleware("http")
    async def _mark(request, call_next):
        logging.getLogger("sqltrace").warning("=== %s %s", request.method, request.url.path)
        return await call_next(request)

app.include_router(pages_router.router)
app.include_router(auth_router.router)
app.include_router(loans_router.router)
app.include_router(readers_router.router)
app.include_router(books_router.router)
app.include_router(summary_router.router)
app.include_router(files_router.router)