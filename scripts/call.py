import httpx, statistics, time, hashlib, sys

BASE = "http://localhost:8000"
LOGIN_PATH = "/auth/login"
LOGIN_BODY = {"username": "demo", "password": "demo"}

# python scripts\call.py <путь> [файл для ответа] [число повторов]
path = sys.argv[1]
out = sys.argv[2] if len(sys.argv) > 2 else None
n = int(sys.argv[3]) if len(sys.argv) > 3 else 30

c = httpx.Client(base_url=BASE, timeout=120, trust_env=False)
resp = c.post(LOGIN_PATH, json=LOGIN_BODY)
print("вход:", resp.status_code)
c.get(path)  # прогрев, в замер не входит
times = []
for _ in range(n):
    t = time.perf_counter()
    r = c.get(path)
    times.append((time.perf_counter() - t) * 1000)
times.sort()
print("статус:", r.status_code, "| размер ответа, байт:", len(r.content))
print("медиана, мс:", round(statistics.median(times), 2),
      "| p95, мс:", round(times[int(0.95 * (len(times) - 1))], 2))
print("SHA256 ответа:", hashlib.sha256(r.content).hexdigest())
try:
    j = r.json()
    if isinstance(j, list):
        print("строк в ответе:", len(j))
except Exception:
    pass
if out:
    open(out, "wb").write(r.content)