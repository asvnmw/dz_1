import asyncio, asyncpg, hashlib, io, os
from PIL import Image, ImageDraw

N = 30  # число книг

def make_image(book_id, kind, w, h):
    # Генерируем шум, чтобы файл был крупным
    img = Image.frombytes("RGB", (w, h), os.urandom(w * h * 3))
    ImageDraw.Draw(img).rectangle((20, 20, 330, 90), fill="white")
    ImageDraw.Draw(img).text((30, 40), f"Book {book_id} {kind}", fill="black")
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=85)
    return buf.getvalue()

async def main():
    # Подключение к базе (возьми из .env)
    conn = await asyncpg.connect("postgresql://app:31151973n@localhost:5432/anastasia_gorokhova")
    ids = [r["id"] for r in await conn.fetch("SELECT id FROM books ORDER BY id LIMIT $1", N)]
    for bid in ids:
        for kind, (w, h) in (("cover", (600, 900)), ("scan", (1000, 1400))):
            data = make_image(bid, kind, w, h)
            await conn.execute(
                "INSERT INTO book_files(book_id, kind, content, size_bytes, sha256) "
                "VALUES($1,$2,$3,$4,$5) ON CONFLICT (book_id, kind) DO NOTHING",
                bid, kind, data, len(data), hashlib.sha256(data).hexdigest())
    await conn.close()
    print("Загружено книг:", len(ids))

asyncio.run(main())