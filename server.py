import json
import mimetypes
import re
import socket
import subprocess
import sys
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, quote, unquote, urlparse

PORT = 8792
HERE = Path(__file__).resolve().parent
VIEW_MAKER = HERE.parent
META = HERE / "meta.json"
PLATFORMS = [
    ("platform/fluency-builder", "Fluency Builder", Path(r"C:\Claude\Fluency Builder"), {
        "test": "https://claude.ai/artifact/QczmbiqsVEQYs845q2LfNX", "test_hint": "線上 Studio（唯一編輯處，改完跟 Claude 說「發布」）",
        "url": "https://tygermath.github.io/imitate-and-practice-reader/",
        "repo": "https://github.com/Tygermath/fluency-builder"}),
    ("platform/assessment", "Assessment 測驗與補測", Path(r"C:\Claude\Assessment"), {
        "test": "https://claude.ai/artifact/DiSgzBrBnHbTcQmqVc52LS", "test_hint": "線上 Studio（唯一編輯處，改完跟 Claude 說「發布」）", "url": ""}),
    ("platform/math-meditation", "Math Meditation", Path(r"C:\Claude\math meditation\app"), {
        "test": "http://127.0.0.1:8771/admin/admin.html", "start": (8771, [["admin/build.py"], ["admin/serve.py"]]),
        "url": "https://tygermath.github.io/mathmeditation/"}),
    ("platform/way-finder", "Way Finder 問題射手", Path(r"C:\Claude\problem solving\polya-worker"), {
        "test": "https://claude.ai/artifact/78QUv37FAqGkoeXg8GjMUY", "test_hint": "線上 Studio（唯一編輯處，改完跟 Claude 說「發布」）",
        "url": "https://tygermath.github.io/way-finder-reader/"}),
    ("platform/knowledge-search", "知識庫搜尋", Path(r"C:\Claude\knowledge management"), {
        "test": "http://127.0.0.1:8765/", "start": (8765, [["server.py", "--no-browser"]])}),
    ("platform/evaluation", "Evaluation 學期成績", Path(r"C:\Claude\evaluation"), {
        "test": "http://127.0.0.1:8796/", "start": (8796, [["server.py"]]),
        "url": "https://script.google.com/macros/s/AKfycbw1Kyk8eQ8pHM_2pAvzrXERMnQfsbU5ALRxfbtTJ3-davjDhh8cYc0zvfHWsdAnYo3wJg/exec"}),
]
MD_NAMES = ["CLAUDE.md", "README.md", "SPEC.md"]
ALLOWED_HOSTS = {f"127.0.0.1:{PORT}", f"localhost:{PORT}"}


def git(path, *args, timeout=60, raw=False):
    r = subprocess.run(["git", *args], cwd=path, capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=timeout,
                       creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    return r.returncode, r.stdout if raw else (r.stdout + r.stderr).strip()


def is_repo(path):
    return (path / ".git").exists()


def md_file(path):
    for n in MD_NAMES:
        if (path / n).is_file():
            return path / n
    return None


def load_meta():
    if META.is_file():
        return json.loads(META.read_text(encoding="utf-8"))
    return {}


def last_sessions():
    latest = {}
    base = Path.home() / "AppData" / "Roaming" / "Claude" / "claude-code-sessions"
    for f in base.glob("*/*/local_*.json"):
        try:
            d = json.loads(f.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        cwd, at = d.get("cwd"), d.get("lastActivityAt") or 0
        if not cwd or d.get("isArchived"):
            continue
        key = str(Path(cwd)).lower()
        if key not in latest or at > latest[key]["at"]:
            latest[key] = {"id": d.get("sessionId"), "title": d.get("title") or "", "at": at}
    return latest


def scan():
    apps = []
    for d in sorted(VIEW_MAKER.iterdir(), key=lambda p: p.name.lower()):
        if d.is_dir() and not d.name.startswith(".") and (is_repo(d) or (d / "CLAUDE.md").is_file()):
            apps.append((f"vm/{d.name}", d.name, d, "module", {}))
    for i, n, p, extra in PLATFORMS:
        if p.is_dir():
            apps.append((i, n, p, "platform", extra))
    return apps


def port_open(port):
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=0.3):
            return True
    except OSError:
        return False


def launch(path, port, cmds):
    exe = Path(sys.executable).with_name("python.exe")
    py = str(exe) if exe.is_file() else sys.executable
    flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    for args in cmds[:-1]:
        subprocess.run([py, *args], cwd=path, capture_output=True, timeout=120, creationflags=flags)
    if port_open(port):
        return True
    subprocess.Popen([py, *cmds[-1]], cwd=path, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                     stderr=subprocess.DEVNULL, creationflags=flags)
    for _ in range(60):
        time.sleep(0.25)
        if port_open(port):
            return True
    return False


def find(app_id):
    for a in scan():
        if a[0] == app_id:
            return a
    return None


def info(app):
    app_id, name, path, kind, extra = app
    md = md_file(path)
    title, url = name, None
    if md:
        text = md.read_text(encoding="utf-8", errors="replace")
        m = re.search(r"^#\s+(.+)$", text, re.M)
        if m and kind == "module":
            title = m.group(1).strip()
        for line in text.splitlines():
            if "線上" in line or "網址" in line:
                u = re.search(r"https?://[^\s>)）`]+", line)
                if u:
                    url = u.group(0)
                    break
    repo = is_repo(path)
    remote = ""
    if repo and (path / ".git" / "config").is_file():
        m = re.search(r'\[remote "origin"\][^\[]*?url\s*=\s*(\S+)', (path / ".git" / "config").read_text(encoding="utf-8", errors="replace"))
        remote = m.group(1) if m else ""
    return {"id": app_id, "folder": name, "title": title, "kind": kind, "path": str(path),
            "md": md.name if md else None, "url": extra.get("url", url), "git": repo,
            "preview": (path / "index.html").is_file(),
            "test": extra.get("test"), "test_hint": extra.get("test_hint"), "launch": "start" in extra,
            "remote": extra.get("repo") or (remote if remote.startswith("http") else "")}


def status(path):
    _, branch = git(path, "branch", "--show-current")
    code, out = git(path, "status", "--porcelain=v1", "-z", "-uall", raw=True)
    files, parts, i = [], out.split("\0"), 0
    while i < len(parts):
        e = parts[i]
        if len(e) > 3:
            entry = {"code": e[:2], "path": e[3:]}
            if e[0] in "RC":
                i += 1
                entry["from"] = parts[i]
            files.append(entry)
        i += 1
    rc, ahead = git(path, "rev-list", "--count", "@{u}..HEAD")
    upstream = rc == 0
    if not upstream:
        ahead = git(path, "rev-list", "--count", "HEAD")[1] if git(path, "rev-parse", "HEAD")[0] == 0 else "0"
    return {"branch": branch, "files": files, "ahead": int(ahead) if ahead.isdigit() else 0,
            "upstream": upstream}


def commit_push(path, message, paths, push):
    log = []
    st = status(path)
    known = set()
    for f in st["files"]:
        known.add(f["path"])
        if "from" in f:
            known.add(f["from"])
    chosen = [p for p in paths if p in known]
    if chosen:
        if not message.strip():
            return False, "請輸入 commit 訊息"
        extra = []
        for f in st["files"]:
            if f["path"] in chosen and "from" in f:
                extra.append(f["from"])
        targets = chosen + [e for e in extra if e not in chosen]
        code, out = git(path, "add", "-A", "--", *targets)
        log.append("$ git add\n" + out)
        if code:
            return False, "\n".join(log)
        code, out = git(path, "commit", "-m", message, "--", *targets)
        log.append("$ git commit\n" + out)
        if code:
            return False, "\n".join(log)
    elif paths:
        return False, "選取的檔案已不在變更清單中，請重新整理"
    if push:
        if st["upstream"]:
            code, out = git(path, "push", timeout=180)
        else:
            code, out = git(path, "push", "-u", "origin", st["branch"], timeout=180)
        log.append("$ git push\n" + out)
        if code:
            return False, "\n".join(log)
    return True, "\n".join(log) or "沒有要做的事"


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send(self, code, body, ctype="application/json; charset=utf-8"):
        data = body if isinstance(body, bytes) else json.dumps(body, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def safe(self):
        if self.headers.get("Host") not in ALLOWED_HOSTS:
            return False
        origin = self.headers.get("Origin")
        return origin is None or origin in {f"http://{h}" for h in ALLOWED_HOSTS}

    def do_GET(self):
        if not self.safe():
            return self.send(403, {"error": "forbidden"})
        u = urlparse(self.path)
        q = {k: v[0] for k, v in parse_qs(u.query).items()}
        if u.path in ("/", "/index.html"):
            return self.send(200, (HERE / "index.html").read_bytes(), "text/html; charset=utf-8")
        if u.path.startswith("/launch/"):
            app = find(unquote(u.path[len("/launch/"):]))
            if not app or "test" not in app[4]:
                return self.send(404, {"error": "找不到這個 app"})
            extra = app[4]
            if "start" in extra and not launch(app[2], *extra["start"]):
                return self.send(500, "本機伺服器啟動失敗".encode("utf-8"), "text/plain; charset=utf-8")
            self.send_response(302)
            self.send_header("Location", extra["test"])
            self.end_headers()
            return
        if u.path.startswith("/preview/"):
            return self.preview(unquote(u.path[len("/preview/"):]), u.query)
        if u.path == "/api/apps":
            meta, last = load_meta(), last_sessions()
            items = [dict(info(a), last=last.get(str(a[2]).lower()), **meta.get(a[0], {})) for a in scan()]
            return self.send(200, {"apps": items})
        app = find(q.get("id", ""))
        if u.path in ("/api/md", "/api/status") and not app:
            return self.send(404, {"error": "找不到這個 app"})
        if u.path == "/api/md":
            md = md_file(app[2])
            if not md:
                return self.send(404, {"error": "沒有 .md 檔"})
            return self.send(200, {"name": md.name, "path": str(md),
                                   "text": md.read_text(encoding="utf-8", errors="replace")})
        if u.path == "/api/status":
            if not is_repo(app[2]):
                return self.send(400, {"error": "不是 git repo"})
            return self.send(200, status(app[2]))
        self.send(404, {"error": "not found"})

    def preview(self, rest, query):
        kind, _, rest = rest.partition("/")
        name, slash, sub = rest.partition("/")
        app = find(f"{kind}/{name}")
        if not app or not (app[2] / "index.html").is_file():
            return self.send(404, {"error": "這個 app 沒有 index.html"})
        if not slash:
            self.send_response(301)
            self.send_header("Location", f"/preview/{quote(kind)}/{quote(name)}/" + (f"?{query}" if query else ""))
            self.end_headers()
            return
        root = app[2].resolve()
        target = (root / sub).resolve()
        if target.is_dir():
            target = target / "index.html"
        if root not in target.parents or ".git" in target.relative_to(root).parts or not target.is_file():
            return self.send(404, b"not found", "text/plain; charset=utf-8")
        ctype = mimetypes.guess_type(target.name)[0] or "application/octet-stream"
        if ctype.startswith("text/") or ctype in ("application/javascript", "application/json"):
            ctype += "; charset=utf-8"
        self.send(200, target.read_bytes(), ctype)

    def do_POST(self):
        if not self.safe() or "application/json" not in (self.headers.get("Content-Type") or ""):
            return self.send(403, {"error": "forbidden"})
        body = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)) or b"{}")
        app = find(body.get("id", ""))
        if not app:
            return self.send(404, {"error": "找不到這個 app"})
        if self.path == "/api/meta":
            meta = load_meta()
            meta[app[0]] = {"topics": list(body.get("topics", [])), "levels": list(body.get("levels", []))}
            META.write_text(json.dumps(meta, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
            return self.send(200, {"ok": True})
        if self.path == "/api/commit":
            if not is_repo(app[2]):
                return self.send(400, {"ok": False, "log": "不是 git repo"})
            ok, log = commit_push(app[2], body.get("message", ""), body.get("paths", []), bool(body.get("push")))
            return self.send(200, {"ok": ok, "log": log, "status": status(app[2])})
        self.send(404, {"error": "not found"})


if __name__ == "__main__":
    url = f"http://127.0.0.1:{PORT}/"
    ThreadingHTTPServer.allow_reuse_address = False
    try:
        server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    except OSError:
        print(f"伺服器已在執行：{url}")
        if "--no-browser" not in sys.argv:
            webbrowser.open(url)
        sys.exit(0)
    print(f"App 設計發展平台：{url}  (Ctrl+C 結束)")
    if "--no-browser" not in sys.argv:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
