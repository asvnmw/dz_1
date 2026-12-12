import csv, os
import matplotlib.pyplot as plt

def load(name):
    p = f"results/{name}.csv"
    if not os.path.exists(p):
        return []
    with open(p, encoding="utf-8-sig") as fh:
        r = csv.reader(fh, delimiter=";")
        next(r)
        return [[float(x) for x in row] for row in r if len(row) == 7]

for sc, title in (("mixed", "Смешанный профиль"), ("heavy", "Тяжёлая операция (GET /api/summary)")):
    before, after = load(f"before_{sc}"), load(f"after_{sc}")
    fig, ax = plt.subplots(figsize=(8, 4.5))
    for rows, label in ((before, "до"), (after, "после")):
        if rows:
            # Убираем дубликаты ступеней (берем последний)
            d = {}
            for r in rows:
                d[int(r[0])] = r[3]
            ax.plot([str(k) for k in sorted(d.keys())], [d[k] for k in sorted(d.keys())], marker="o", label=label)
    ax.axhline(500, color="red", linestyle="--", label="порог 500 мс")
    ax.set_yscale("log")
    ax.set_xlabel("Частота, зап/с")
    ax.set_ylabel("p95, мс")
    ax.set_title(title)
    ax.legend()
    ax.grid(alpha=.3)
    fig.savefig(f"results/plot_{sc}.png", dpi=200, bbox_inches="tight")
    print(f"Сохранен график для {sc}")