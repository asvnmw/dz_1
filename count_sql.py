import sys

marker = "SQLQ|=== " + sys.argv[1]
lines = open("sql.log", encoding="utf-8", errors="ignore").read().splitlines()

# Ищем все маркеры, берем последний (самый свежий вызов)
idx = [i for i, l in enumerate(lines) if l.startswith(marker)]
if not idx:
    sys.exit("маркер не найден: " + marker)

# Берем строки после последнего маркера
seg = lines[idx[-1] + 1:]

# Обрезаем по следующему маркеру (если он есть)
for j, l in enumerate(seg):
    if l.startswith("SQLQ|==="):
        seg = seg[:j]
        break

# Считаем SQL-запросы
n = sum(1 for l in seg if l.startswith(("SQLQ|SELECT", "SQLQ|INSERT", "SQLQ|UPDATE", "SQLQ|DELETE")))
print("Запросов за последний вызов:", n)