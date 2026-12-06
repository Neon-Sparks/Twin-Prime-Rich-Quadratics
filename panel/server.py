"""Control panel for the twin-rich quadratics project: a small local web server and one page.

  python panel/server.py               start it and open the page in the browser
  python panel/server.py --no-browser  start it without opening the browser

Listens on 127.0.0.1 only (port 8790, or the next free one up to 8799). Standard library only. Runs one job at a
time as its own process, from a fixed list of actions with checked numbers (never a shell command from the page).
Every job's output goes to logs/panel_YYYYMMDD_HHMMSS_<action>.log.
"""
import datetime
import json
import os
import subprocess
import sys
import threading
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SOFT = os.path.join(ROOT, "software")
RESULTS = os.path.join(ROOT, "results")
LOGS = os.path.join(ROOT, "logs")
STOP_FILE = os.path.join(RESULTS, "STOP")
PAGE = os.path.join(HERE, "index.html")
FIG = os.path.join(ROOT, "report", "figures", "twin_digits.png")
FIG2 = os.path.join(ROOT, "report", "figures", "fig_run2.png")
DATA = os.path.join(RESULTS, "twin_digits.json")
PORTS = range(8790, 8800)
HEADER = "X-Twin-Panel"

# action -> (needs the card, description, function building the argument list from checked numbers)
def _run_args(p):
    args = ["twin_digits.py", "run", str(p["d1"]), str(p["d2"]), str(p["minutes"])]
    if p.get("seed") == "new":
        args += ["--seed", "new"]
    elif p.get("seed") not in (None, "", "main"):
        args += ["--seed", str(int(p["seed"]))]
    return args


ACTIONS = {
    "run": (True, "search sizes D1 to D2", _run_args),
    "selftest": (True, "card self-test", lambda p: ["twin_gpu.py", "selftest"]),
    "cpu_checks": (False, "processor checks", lambda p: [os.path.join("..", "tests", "test_cpu.py")]),
    "plan": (False, "show the plan for sizes D1 to D2", lambda p: ["twin_digits.py", "plan", str(p["d1"]), str(p["d2"])]),
    "count": (False, "count twin values of every winner (n < 100,000)", lambda p: ["twin_digits.py", "count"]),
    "record": (False, "rebuild the table and the graph", lambda p: ["twin_record.py"]),
    "check_small": (False, "check sizes 1 to 6 on the processor", lambda p: ["check_small.py", "6"]),
    "verify": (True, "proven range for every best A", lambda p: ["twin_verify.py", "interval"]),
    "exact": (False, "exact C2 from class numbers (up to 36 digits)", lambda p: ["twin_verify.py", "exact", "36"]),
}

LOCK_FILE = os.path.join(RESULTS, "RUNNING")


def alive(pid):
    """Is process `pid` running? (Windows: OpenProcess + exit code; elsewhere: /proc or kill 0.)"""
    if os.name == "nt":
        import ctypes
        k = ctypes.windll.kernel32
        h = k.OpenProcess(0x1000, False, pid)          # PROCESS_QUERY_LIMITED_INFORMATION
        if not h:
            return False
        code = ctypes.c_ulong()
        k.GetExitCodeProcess(h, ctypes.byref(code))
        k.CloseHandle(h)
        return code.value == 259                        # STILL_ACTIVE
    try:
        os.kill(pid, 0)
        return True
    except OSError:
        return False


def outside_search():
    """Process id of a search started outside the panel that still holds the card, else None."""
    try:
        pid = int(open(LOCK_FILE).read().strip())
    except (OSError, ValueError):
        return None
    mine = job["proc"].pid if job["proc"] is not None and job["proc"].poll() is None else None
    return pid if pid != mine and alive(pid) else None


lock = threading.Lock()
job = {"proc": None, "action": None, "log": None, "started": None, "args": None}
history = []


def check_params(action, p):
    out = {}
    if action in ("run", "plan"):
        d1, d2 = int(p.get("d1", 0)), int(p.get("d2", 0))
        if not (1 <= d1 <= d2 <= 300):
            raise ValueError("sizes must satisfy 1 <= D1 <= D2 <= 300")
        out.update(d1=d1, d2=d2)
    if action == "run":
        m = float(p.get("minutes", 2))
        if not (0.1 <= m <= 600):
            raise ValueError("minutes must be between 0.1 and 600")
        out["minutes"] = m
        seed = str(p.get("seed", "main")).strip()
        if seed not in ("main", "new", "") and not (seed.isdigit() and len(seed) <= 12):
            raise ValueError("seed must be blank, 'new' or a whole number")
        out["seed"] = seed
    return out


def start(action, p):
    with lock:
        if job["proc"] is not None and job["proc"].poll() is None:
            raise RuntimeError(f"a job is already running ({job['action']}); stop it first")
        if action not in ACTIONS:
            raise ValueError("unknown action")
        if ACTIONS[action][0] and outside_search():
            raise RuntimeError("a search started outside the panel is using the card; wait for it to finish")
        params = check_params(action, p)
        args = ACTIONS[action][2](params)
        if os.path.exists(STOP_FILE):
            os.remove(STOP_FILE)
        os.makedirs(LOGS, exist_ok=True)
        stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        log = os.path.join(LOGS, f"panel_{stamp}_{action}.log")
        fh = open(log, "w", encoding="utf-8")
        env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUNBUFFERED="1")
        proc = subprocess.Popen([sys.executable, "-u"] + args, cwd=SOFT, stdout=fh, stderr=subprocess.STDOUT, env=env,
                                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        job.update(proc=proc, action=action, log=log, started=time.time(), args=args, fh=fh)
        history.insert(0, {"action": action, "args": " ".join(args), "log": os.path.basename(log),
                           "started": stamp, "status": "running"})
        return {"ok": True, "log": os.path.basename(log)}


def stop(force=False):
    with lock:
        p = job["proc"]
        if p is None or p.poll() is not None:
            return {"ok": True, "note": "nothing running"}
        if force:
            p.terminate()
            return {"ok": True, "note": "stopped at once"}
        open(STOP_FILE, "w").close()
        return {"ok": True, "note": "stop requested: the search stops at its next check (within a minute or so)"}


redraw = {"data_time": None, "busy": False}


def auto_redraw():
    """Redraw the table and graphs in the background whenever twin_digits.json changes (a size has finished)."""
    try:
        t = os.path.getmtime(DATA)
    except OSError:
        return
    with lock:
        if redraw["busy"] or t == redraw["data_time"]:
            return
        redraw.update(busy=True, data_time=t)

    def work():
        try:
            time.sleep(2)                                 # let the search finish writing the file
            env = dict(os.environ, PYTHONIOENCODING="utf-8")
            for args in (["twin_record.py"], ["twin_figures.py", "run2"]):
                subprocess.run([sys.executable] + args, cwd=SOFT, env=env, capture_output=True, timeout=300,
                               creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        finally:
            redraw["busy"] = False
    threading.Thread(target=work, daemon=True).start()


def newest_log():
    try:
        logs = [os.path.join(LOGS, f) for f in os.listdir(LOGS) if f.endswith(".log")]
        return max(logs, key=os.path.getmtime) if logs else None
    except OSError:
        return None


def tail(path, n=60):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            lines = [ln.rstrip() for ln in f if "CUDA path" not in ln and "warnings.warn" not in ln]
        return lines[-n:]
    except OSError:
        return []


def gpu_status():
    try:
        out = subprocess.run(["nvidia-smi", "--query-gpu=name,utilization.gpu,memory.used,memory.total",
                              "--format=csv,noheader,nounits"], capture_output=True, text=True, timeout=5,
                             creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)).stdout.strip()
        name, util, used, total = [x.strip() for x in out.split(",")]
        return {"name": name, "util": int(util), "mem_used": int(used), "mem_total": int(total)}
    except Exception:
        return None


def state():
    with lock:
        p = job["proc"]
        running = p is not None and p.poll() is None
        if p is not None and not running and history and history[0]["status"] == "running":
            history[0]["status"] = "finished" if p.returncode == 0 else f"ended (code {p.returncode})"
            try:
                job["fh"].close()
            except Exception:
                pass
        cur = {"action": job["action"], "running": running, "log": os.path.basename(job["log"]) if job["log"] else None,
               "seconds": round(time.time() - job["started"]) if job["started"] else None,
               "stop_requested": os.path.exists(STOP_FILE), "outside_search": outside_search()}
        lines = tail(job["log"]) if job["log"] else []
    if cur["outside_search"] and not running:            # a search started from the command line: show its log
        lg = newest_log()
        cur.update(action="search started outside the panel", log=os.path.basename(lg) if lg else None, seconds=None)
        lines = tail(lg) if lg else []
    auto_redraw()
    rec = {}
    try:
        with open(os.path.join(RESULTS, "twin_record.json"), encoding="utf-8") as f:
            rec = json.load(f)
    except (OSError, ValueError):
        pass
    try:
        with open(DATA, encoding="utf-8") as f:
            raw = json.load(f)
        live = {D: r["best"][0] | {"method": r["method"]} for D, r in raw.get("sizes", {}).items() if r.get("best")}
        run2 = {D: r["best"][0] | {"method": r["method"]} for D, r in raw.get("runs", {}).get("v2", {}).items()
                if r.get("best")}
    except (OSError, ValueError, KeyError):
        live, run2 = {}, {}
    return {"job": cur, "log": lines, "history": history[:15], "record": rec, "main_run": live, "run2": run2,
            "gpu": gpu_status(), "figure": os.path.exists(FIG),
            "figure_time": os.path.getmtime(FIG) if os.path.exists(FIG) else None,
            "figure2_time": os.path.getmtime(FIG2) if os.path.exists(FIG2) else None,
            "actions": {k: {"card": v[0], "what": v[1]} for k, v in ACTIONS.items()}}


class Handler(BaseHTTPRequestHandler):
    server_version = "TwinPanel/1"

    def log_message(self, *a):
        pass

    def _host_ok(self):
        host = self.headers.get("Host", "")
        return host in (f"127.0.0.1:{self.server.server_port}", f"localhost:{self.server.server_port}")

    def _send(self, code, body, ctype="application/json"):
        data = body if isinstance(body, bytes) else json.dumps(body).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if not self._host_ok():
            return self._send(403, {"error": "bad host"})
        path = self.path.split("?")[0]
        if path == "/":
            with open(PAGE, "rb") as f:
                return self._send(200, f.read(), "text/html; charset=utf-8")
        if path == "/api/state":
            return self._send(200, state())
        for name, fig in (("/figure.png", FIG), ("/figure2.png", FIG2)):
            if path == name and os.path.exists(fig):
                with open(fig, "rb") as f:
                    return self._send(200, f.read(), "image/png")
        self._send(404, {"error": "not found"})

    def do_POST(self):
        # only the page itself can post: right host, JSON body and the panel's own header (a cross-site form cannot set it)
        if not self._host_ok() or self.headers.get(HEADER) != "1" or \
                not self.headers.get("Content-Type", "").startswith("application/json"):
            return self._send(403, {"error": "refused"})
        try:
            n = min(int(self.headers.get("Content-Length", 0)), 10000)
            body = json.loads(self.rfile.read(n) or b"{}")
            if self.path == "/api/start":
                return self._send(200, start(str(body.get("action")), body.get("params", {})))
            if self.path == "/api/stop":
                return self._send(200, stop(bool(body.get("force"))))
            return self._send(404, {"error": "not found"})
        except (ValueError, RuntimeError) as e:
            return self._send(400, {"error": str(e)})


def main():
    for port in PORTS:
        try:
            srv = ThreadingHTTPServer(("127.0.0.1", port), Handler)
            break
        except OSError:
            continue
    else:
        sys.exit("no free port between 8790 and 8799")
    url = f"http://127.0.0.1:{port}/"
    print(f"Twin-rich quadratics control panel: {url}  (Ctrl+C to quit)", flush=True)
    if "--no-browser" not in sys.argv:
        threading.Timer(0.8, lambda: webbrowser.open(url)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
