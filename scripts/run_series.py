import subprocess, sys, os, threading, time, statistics
import psutil

# python scripts\run_series.py <префикс> <скрипт k6> <ступени через запятую> [PID сервера]
prefix, script, rates = sys.argv[1], sys.argv[2], sys.argv[3].split(",")
pid = int(sys.argv[4]) if len(sys.argv) > 4 else None
os.makedirs("results", exist_ok=True)

def sample_cpu(proc, stop, out):
    proc.cpu_percent(None)
    while not stop.is_set():
        time.sleep(1)
        out.append(proc.cpu_percent(None))

for r in rates:
    subprocess.run(["psql", "-c", "UPDATE copies SET is_available = true"],
                   check=True, stdout=subprocess.DEVNULL)
    samples, stop, th = [], threading.Event(), None
    if pid:
        th = threading.Thread(target=sample_cpu, args=(psutil.Process(pid), stop, samples))
        th.start()
    print(f"\n=== {prefix}: {r} зап/с ===", flush=True)
    subprocess.run(["k6", "run", "-e", f"RATE={r}",
                    f"--summary-export=results/{prefix}_{r}.json", script])
    if pid:
        stop.set(); th.join()
        line = (f"CPU сервера, % одного ядра: медиана {statistics.median(samples):.1f}, "
                f"максимум {max(samples):.1f} (замеров {len(samples)})")
        print(line)
        open(f"results/{prefix}_{r}_cpu.txt", "w", encoding="utf-8").write(line)