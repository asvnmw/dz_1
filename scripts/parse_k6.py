import json, glob, re, sys, csv

prefix = sys.argv[1]
rows = []
for f in glob.glob(f"results/{prefix}_*.json"):
    m = re.search(r"_(\d+)\.json$", f)
    if not m:
        continue
    rate = int(m.group(1))
    d = json.load(open(f, encoding="utf-8"))["metrics"]
    g = lambda name: d.get(name, {}).get("values", d.get(name, {}))
    dur, failed, dropped, reqs = g("http_req_duration"), g("http_req_failed"), g("dropped_iterations"), g("http_reqs")
    rows.append([rate,
                 round(reqs.get("rate", 0), 2),
                 round(dur.get("med", 0), 2),
                 round(dur.get("p(95)", 0), 2),
                 round(dur.get("max", 0), 2),
                 round(100 * failed.get("value", failed.get("rate", 0)), 2),
                 int(dropped.get("count", 0))])
rows.sort()
head = ["Задано", "Факт", "p50", "p95", "Макс", "Ошибки %", "Пропуски"]
with open(f"results/{prefix}.csv", "w", encoding="utf-8-sig", newline="") as fh:
    w = csv.writer(fh, delimiter=";")
    w.writerow(head); w.writerows(rows)
print("\t".join(head))
for r in rows:
    print("\t".join(map(str, r)))