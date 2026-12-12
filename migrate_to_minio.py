import asyncio, asyncpg, hashlib, io, os
from minio import Minio

# Параметры подключения
DATABASE_DSN = "postgresql://app:31151973n@localhost:5432/anastasia_gorokhova"
MINIO_ENDPOINT = "127.0.0.1:9000"
MINIO_ACCESS_KEY = "minioadmin"
MINIO_SECRET_KEY = "minioadmin"
BUCKET = "anastasia-gorokhova-covers"

client = Minio(MINIO_ENDPOINT, access_key=MINIO_ACCESS_KEY, secret_key=MINIO_SECRET_KEY, secure=False)

async def main():
    conn = await asyncpg.connect(DATABASE_DSN)
    # Берем только те файлы, которые еще не перенесены (content не пустой)
    rows = await conn.fetch("SELECT id, book_id, kind, content, sha256 FROM book_files WHERE content IS NOT NULL")
    print(f"Найдено файлов для переноса: {len(rows)}")
    
    for r in rows:
        key = f"books/{r['book_id']}/{r['kind']}.jpg"
        data = bytes(r["content"])
        
        # Загружаем в MinIO
        client.put_object(BUCKET, key, io.BytesIO(data), len(data), content_type="image/jpeg")
        
        # Скачиваем обратно для проверки
        back = client.get_object(BUCKET, key)
        got = back.read()
        back.close()
        back.release_conn()
        
        # Проверяем хэш
        assert hashlib.sha256(got).hexdigest() == r["sha256"], f"Хэш не совпал для {key}"
        
        # Если всё ок, удаляем байты из базы и записываем ключ
        await conn.execute("UPDATE book_files SET object_key=$1, content=NULL WHERE id=$2", key, r["id"])
    
    await conn.close()
    print("Перенос завершен успешно.")

asyncio.run(main())