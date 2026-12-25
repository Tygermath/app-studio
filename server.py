import hashlib
import html
import io
import json
import mimetypes
import os
import re
import shutil
import socket
import subprocess
import sys
import time
import webbrowser
import zipfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, quote, unquote, urlparse

PORT = 8792
HERE = Path(__file__).resolve().parent
VIEW_MAKER = HERE.parent
META = HERE / "meta.json"
AG = Path(r"C:\Antigravity")
AIA = Path(r"C:\AI Agents")
CODEX = Path.home() / "Documents" / "Codex"
SCAN_ROOTS = {AG: "antigravity", AIA: "antigravity", Path(r"C:\ChatGPT"): "chatgpt", CODEX: "chatgpt"}
AGY = shutil.which("agy") or str(Path.home() / "AppData" / "Local" / "agy" / "bin" / "agy.exe")
APPS = [
    ("ag/escalator", "電扶梯階梯幾何與運動", AG / "escalator", "小模組", {
        "author": "antigravity", "subject": "數學",
        "url": "https://escalator.brucemath.workers.dev/", "note": "Cloudflare Workers（wrangler.jsonc）"}),
    ("ag/factor-rainbow", "因數彩虹 Factor Rainbow", AG / "dist", "小模組", {
        "author": "antigravity", "subject": "數學", "note": "動畫由 C:\\Antigravity\\make_factor_pairs_animation.py 產生"}),
    ("ag/junior", "觀測與描述變化量", AG / "junior", "小模組", {"author": "antigravity", "subject": "數學"}),
    ("ag/math-drills", "九年級數學練習平台（2B 9.1）", AG / "math drills", "小模組", {"author": "antigravity", "subject": "數學"}),
    ("ag/dictionary", "查字典 → 背單字", AG / "dictionary-split", "小模組", {
        "author": "antigravity", "subject": "英文",
        "url": "https://dictionary-auw.pages.dev/", "note": "拆檔版；原始單檔版在 readings/translator.html"}),
    ("ag/readings", "Struggle is Good, I Want to Fly! 精熟閱讀", AG / "readings", "小模組", {
        "author": "antigravity", "subject": "英文"}),
    ("ag/natural-response", "Natural Response 情境回應", AG / "natural response", "小模組", {
        "author": "antigravity", "subject": "英文", "web": "public",
        "url": "https://tygermath.github.io/natural-response/", "repo": "https://github.com/Tygermath/natural-response"}),
    ("ag/movie-21", "21（電影）單字卡與理解測驗", AG / "publish" / "21", "小模組", {"author": "antigravity", "subject": "英文"}),
    ("ag/la-la-land", "La La Land 單字卡與理解測驗", AG / "publish" / "La La Land", "小模組", {
        "author": "antigravity", "subject": "英文"}),
    ("ag/zh-en-translator", "中翻英情境翻譯與跟述練習器", AIA / "vocabulary" / "translator_app", "小模組", {
        "author": "antigravity", "subject": "英文",
        "test": "http://127.0.0.1:8765/", "test_hint": "先執行 start_translator.bat（server.py，port 8765）"}),
    ("ag/beitou-day-trip", "北投文化綠意一日遊", AG / "travel", "小模組", {
        "author": "antigravity", "subject": "生活",
        "url": "https://tygermath.github.io/beitou-day-trip/", "repo": "https://github.com/Tygermath/beitou-day-trip"}),
    ("gpt/language-parent", "Language Parent 英文情境教練", Path(r"C:\ChatGPT\dialogue\language-parent"), "小模組", {
        "author": "chatgpt", "subject": "英文", "web": "public",
        "url": "https://language-parent-practice-1024.brucemath.chatgpt.site/",
        "repo": "https://github.com/Tygermath/spontaneity", "note": "ChatGPT Sites；測試網站只有前端，雲端同步要 npm run dev"}),
    ("gpt/struggle-reading", "Struggle is Good, I Want to Fly 精熟閱讀", Path(r"C:\ChatGPT\reading"), "小模組", {
        "author": "chatgpt", "subject": "英文", "web": "site/dist",
        "url": "https://struggle-is-good-i-want-to-fly-highlighted.pages.dev/",
        "note": "Cloudflare Pages；由 work/build.py 產生 site/dist"}),
    ("gpt/quiz2b-practice", "115-1 Quiz2B-9-1 練習", CODEX / "math" / "quiz2b-practice-site", "小模組", {
        "author": "chatgpt", "subject": "數學", "web": "out", "url": "https://115-1-quiz2b-9-1.pages.dev/", "nogit": True,
        "note": "Cloudflare Pages；git 屬 Codex 沙箱帳號"}),
    ("gpt/prime-factorization", "1.1 質因數分解練習", CODEX / "math" / "practice-site", "小模組", {
        "author": "chatgpt", "subject": "數學", "test": "http://localhost:5173/", "test_hint": "先在資料夾執行 npm run dev",
        "nogit": True, "note": "ChatGPT Sites（vinext）；git 屬 Codex 沙箱帳號"}),
    ("gpt/solid-former", "立體成形探索器", CODEX / "2026-11-04" / "how-a-prism-or-cylinder-is", "小模組", {
        "author": "chatgpt", "subject": "數學"}),
    ("gpt/escalator-diagrams", "電扶梯坡度示意圖", CODEX / "escalator", "圖片", {
        "author": "chatgpt", "subject": "數學", "note": "由 generate_diagrams.js 產生 SVG／PNG"}),
    ("video/holy-child", "聖嬰怎麼長這樣？", Path(r"C:\Claude\golden ratio\video"), "影片", {
        "subject": "數學", "media": Path(r"C:\Claude\golden ratio\video\聖嬰怎麼長這樣.mp4"),
        "note": "黃金比例單元引起動機；改 scenes.py 後 python build.py"}),
    ("video/marseille", "馬賽公寓", Path(r"C:\Claude\golden ratio\video-marseille"), "影片", {
        "subject": "數學", "media": Path(r"C:\Claude\golden ratio\video-marseille\馬賽公寓.mp4"),
        "note": "含電影海報（有版權），只能課堂播放，不要公開上傳"}),
    ("video/ag-madonna", "聖母與聖嬰畫", AIA / "vocabulary" / "madonna_child_video", "影片", {
        "author": "antigravity", "subject": "數學", "media": AIA / "vocabulary" / "聖母與聖嬰畫.mp4",
        "note": "影片檔在上一層 vocabulary"}),
    ("video/ag-marseille", "馬賽公寓", AIA / "vocabulary" / "marseille_video", "影片", {
        "author": "antigravity", "subject": "數學", "media": AIA / "vocabulary" / "馬賽公寓.mp4",
        "note": "影片檔在上一層 vocabulary"}),
]
PLATFORMS = [
    ("platform/fluency-builder", "Fluency Builder", Path(r"C:\Claude\Fluency Builder"), {
        "test": "http://127.0.0.1:8770/", "start": (8770, [["make_local.py"], ["serve_local.py"]]),
        "url": "https://tygermath.github.io/imitate-and-practice-reader/",
        "repo": "https://github.com/Tygermath/fluency-builder"}),
    ("platform/assessment", "Assessment", Path(r"C:\Claude\Assessment"), {
        "test": "http://127.0.0.1:8790/", "start": (8790, [["make_local.py"], ["serve_local.py"]]),
        "url": "https://tygermath.github.io/assessment-reader/"}),
    ("platform/math-meditation", "Lens Maker", Path(r"C:\Claude\math meditation\app"), {
        "test": "http://127.0.0.1:8771/admin/admin.html", "start": (8771, [["admin/build.py"], ["admin/serve.py"]]),
        "built": ["index.html", "admin/admin.html"],
        "url": "https://tygermath.github.io/mathmeditation/"}),
    ("platform/way-finder", "Way Finder 問題射手", Path(r"C:\Claude\problem solving\polya-worker"), {
        "test": "http://127.0.0.1:8788/", "start": (8788, [["make_local.py"], ["serve_local.py"]]),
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


def save_meta(meta):
    META.write_text(json.dumps(meta, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")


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


PLATFORM_SUBJECT = {"platform/fluency-builder": "數學", "platform/assessment": "數學",
                    "platform/math-meditation": "數學", "platform/way-finder": "數學"}


def scan():
    apps = []
    for d in sorted(VIEW_MAKER.iterdir(), key=lambda p: p.name.lower()):
        if d.is_dir() and not d.name.startswith(".") and (is_repo(d) or (d / "CLAUDE.md").is_file()):
            apps.append((f"vm/{d.name}", d.name, d, "小模組", {"subject": "數學"}))
    for i, n, p, extra in PLATFORMS:
        if p.is_dir():
            apps.append((i, n, p, "平台", dict(extra, subject=PLATFORM_SUBJECT.get(i))))
    for a in APPS:
        if a[2].is_dir():
            apps.append(a)
    for d in load_meta().get("_added", []):
        f = Path(d["media"])
        if f.is_file():
            apps.append((d["id"], d["name"], f.parent, d.get("kind", "圖片"), {
                "author": d.get("author", "claude"), "subject": d.get("subject"), "media": f, "nogit": True}))
    return apps


BRAIN = Path.home() / ".gemini" / "antigravity" / "brain"
RECENT_ROOTS = {"claude": [Path(r"C:\Claude")], "antigravity": [AG, AIA, BRAIN],
                "chatgpt": [Path(r"C:\ChatGPT"), CODEX]}
PRUNE = {"node_modules", ".git", "__pycache__", "work", "previews", "scratch", "venv", "browser_sandbox",
         "browser_evidence", "assets"}
NOT_WORKS = [Path(r"C:\Claude\imitate-and-practice")]
IMG_EXT = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".svg"}
VID_EXT = {".mp4", ".webm", ".mov"}
recent_cache = {}


def downloaded(fp):
    try:
        with open(f"{fp}:Zone.Identifier", "rb"):
            return True
    except OSError:
        return False


def brain_current(conv):
    latest, refs, every = 0, set(), set()
    for md in conv.glob("*.md"):
        try:
            names = set(re.findall(r"([\w\-]+\.(?:png|jpe?g|webp|gif|svg))", md.read_text(encoding="utf-8", errors="replace"), re.I))
            at = md.stat().st_mtime
            mj = md.with_name(md.name + ".metadata.json")
            if mj.is_file():
                u = json.loads(mj.read_text(encoding="utf-8")).get("updatedAt", "")
                if u:
                    at = time.mktime(time.strptime(u[:19], "%Y-%m-%dT%H:%M:%S")) - time.timezone
        except (OSError, ValueError):
            continue
        every |= {n.lower() for n in names}
        if names and at > latest:
            latest, refs = at, names
    return latest, {n.lower() for n in refs}, every


def recent(days):
    apps = scan()
    meta = load_meta()
    taken = [a[2] for a in apps if not a[0].startswith("added/")] + [HERE] + NOT_WORKS
    skip = {str(a[4]["media"]).lower() for a in apps if "media" in a[4]}
    skip |= {f.lower() for f in meta.get("_ignored", [])}
    reg_sizes = {}
    for a in apps:
        if "media" in a[4] and Path(a[4]["media"]).is_file():
            reg_sizes.setdefault(Path(a[4]["media"]).stat().st_size, []).append(Path(a[4]["media"]))
    reg_hashes = {}
    since = time.time() - days * 86400
    found, seen, brain_info = [], {}, {}
    for author, roots in RECENT_ROOTS.items():
        for r in roots:
            if not r.is_dir():
                continue
            for top, dirs, files in os.walk(r):
                t = Path(top)
                if any(t == x or x in t.parents for x in taken) or (r == BRAIN and t != BRAIN and t.parent != BRAIN):
                    dirs[:] = []
                    continue
                dirs[:] = [d for d in dirs if d not in PRUNE and not d.startswith((".", "prev"))
                           and not d.lower().endswith("work")]
                for f in files:
                    ext = os.path.splitext(f)[1].lower()
                    if ext not in IMG_EXT | VID_EXT:
                        continue
                    fp = t / f
                    try:
                        st = fp.stat()
                    except OSError:
                        continue
                    if st.st_mtime < since or st.st_size < 20000 or str(fp).lower() in skip or downloaded(fp):
                        continue
                    old = False
                    if r == BRAIN:
                        if t not in brain_info:
                            brain_info[t] = brain_current(t)
                        cutoff, cur, every = brain_info[t]
                        if f.lower() not in every and (not every or st.st_mtime <= cutoff + 5):
                            continue
                        old = f.lower() in every and f.lower() not in cur
                    found.append({"path": str(fp), "name": f, "author": author, "size": st.st_size,
                                  "mtime": int(st.st_mtime * 1000), "type": "影片" if ext in VID_EXT else "圖片",
                                  "temp": r == BRAIN, "old": old, "conv": str(t) if r == BRAIN else None,
                                  "key": peek_key(fp)})
    found.sort(key=lambda x: (x["temp"], -x["mtime"]))
    out = []
    for item in found:
        h = (item["size"], file_hash(Path(item["path"])))
        if item["size"] in reg_sizes:
            if item["size"] not in reg_hashes:
                reg_hashes[item["size"]] = {file_hash(f) for f in reg_sizes[item["size"]]}
            if h[1] in reg_hashes[item["size"]]:
                continue
        if h in seen:
            first = seen[h]
            first.setdefault("copies", []).append(item["path"])
            if item["temp"] and not first["temp"]:
                item["copied"] = True
            if item["temp"]:
                first["old"] = item["old"] if not first.get("brain") else first["old"] and item["old"]
                first["brain"] = True
            continue
        item["brain"] = item["temp"]
        seen[h] = item
        out.append(item)
    saved = {i["conv"] for i in found if i["temp"] and i.get("copied")}
    for i in out:
        if i["temp"] and not i.get("copies") and i["conv"] in saved:
            i["old"] = True
    out.sort(key=lambda x: -x["mtime"])
    recent_cache.clear()
    recent_cache.update({i["key"]: i for i in out})
    return out


def read_text(path):
    data = path.read_bytes()
    if data[:2] in (b"\xff\xfe", b"\xfe\xff"):
        return data.decode("utf-16", errors="replace")
    return data.decode("utf-8-sig", errors="replace")


def web_root(app):
    return app[2] / app[4].get("web", "")


SHARE_TEXT = {".html", ".htm", ".js", ".mjs", ".css", ".json", ".svg", ".webmanifest"}
SHARE_SKIP = {".md", ".py", ".cmd", ".bat", ".ps1", ".log", ".map"}


def can_export(app):
    return (app[2] != HERE and not app[0].startswith("platform/") and "media" not in app[4]
            and (web_root(app) / "index.html").is_file())


def share_files(root):
    pool = {}
    for top, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in ("node_modules", "__pycache__", "backups") and not d.startswith(".")]
        for f in files:
            p = Path(top) / f
            if not f.startswith(".") and f != "design.json" and p.suffix.lower() not in SHARE_SKIP:
                pool[p.relative_to(root).as_posix()] = p
    used = ["index.html"]
    for rel in used:
        if pool[rel].suffix.lower() not in SHARE_TEXT:
            continue
        text = unquote(read_text(pool[rel]))
        for k in pool:
            if k in used:
                continue
            folder, _, name = k.rpartition("/")
            if re.search(r"(?<![\w.-])" + re.escape(name) + r"(?![\w-])", text) or (
                    folder and re.search(re.escape(folder) + r"/[\"'`$]", text)):
                used.append(k)
    return {k: pool[k] for k in used}


def share_name(app):
    m = re.search(r"<title[^>]*>(.*?)</title>", read_text(web_root(app) / "index.html"), re.S | re.I)
    name = html.unescape(m.group(1)) if m and m.group(1).strip() else info(app)["title"]
    name = name.translate(str.maketrans('\\/:*?"<>|', "＼／：＊？＂＜＞｜"))
    return re.sub(r"[\s\x00-\x1f]+", " ", name).strip(" .")[:100] or app[0].split("/")[-1]


def export(app):
    name, files = share_name(app), share_files(web_root(app))
    if len(files) == 1:
        return name + ".html", files["index.html"].read_bytes(), "text/html; charset=utf-8"
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for rel, p in files.items():
            z.write(p, name + ".html" if rel == "index.html" else rel)
    return name + ".zip", buf.getvalue(), "application/zip"


def peek_key(path):
    return hashlib.md5(str(path).lower().encode()).hexdigest()[:10]


def file_hash(path):
    return hashlib.md5(path.read_bytes()).hexdigest()


def guess_title(d, web):
    if web is not None:
        m = re.search(r"<title[^>]*>(.*?)</title>", read_text(d / web / "index.html"), re.S | re.I)
        if m and m.group(1).strip():
            return " ".join(m.group(1).split())
    md = md_file(d)
    if md:
        for line in read_text(md).splitlines():
            if line.startswith("# "):
                return line[2:].strip()
    return None


def newest(d):
    t = d.stat().st_mtime
    for top, dirs, files in os.walk(d):
        dirs[:] = [x for x in dirs if x not in (".git", "node_modules", "__pycache__")]
        for f in files:
            t = max(t, os.path.getmtime(os.path.join(top, f)))
    return int(t * 1000)


BUILD_DIRS = {"node_modules", "__pycache__", "local", "test-local", "work", "backups"}


def updated(app):
    path, extra = app[2], app[4]
    if "media" in extra:
        return int(extra["media"].stat().st_mtime * 1000)
    built = {str(path / b) for b in extra.get("built", [])}
    t, stack = 0, [str(path)]
    while stack:
        with os.scandir(stack.pop()) as entries:
            for e in entries:
                if e.name.startswith("."):
                    continue
                if e.is_dir(follow_symlinks=False):
                    if e.name not in BUILD_DIRS:
                        stack.append(e.path)
                elif e.name != "design.json" and not e.name.lower().endswith(".md") and e.path not in built:
                    t = max(t, e.stat().st_mtime)
    return int(t * 1000)


def unregistered(ignored):
    apps = scan()
    taken = [a[2] for a in apps] + [HERE, AG / "app-studio", Path(r"C:\ChatGPT\app-studio")] + [Path(f) for f in ignored]
    known = {}
    for a in apps:
        page = web_root(a) / "index.html"
        if page.is_file():
            known[file_hash(page)] = a[1]
    found = []

    def walk(d, depth, author):
        if any(d == t or t in d.parents for t in taken):
            return
        marks = [m for m in ("index.html", "package.json", ".git", "server.py") if (d / m).exists()]
        if marks and d not in SCAN_ROOTS:
            web = next((w for w in ("", "public", "static", "dist") if (d / w / "index.html").is_file()), None)
            page = d / web / "index.html" if web is not None else None
            found.append({"folder": str(d), "path": str(d), "marks": marks, "title": guess_title(d, web),
                          "author": author, "same_as": known.get(file_hash(page)) if page else None,
                          "mtime": newest(d), "key": peek_key(d) if web is not None else None, "web": web})
            return
        if depth < 3:
            try:
                children = sorted(d.iterdir())
            except OSError:
                return
            for c in children:
                if c.is_dir() and not c.name.startswith(".") and c.name != "node_modules":
                    walk(c, depth + 1, author)

    for r, author in SCAN_ROOTS.items():
        if r.is_dir():
            walk(r, 0, author)
    return found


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
        text = read_text(md)
        m = re.search(r"^#\s+(.+)$", text, re.M)
        if m and app_id.startswith("vm/"):
            title = m.group(1).strip()
        for line in text.splitlines():
            if "線上" in line or "網址" in line:
                u = re.search(r"https?://[^\s>)）`]+", line)
                if u:
                    url = u.group(0)
                    break
    repo = is_repo(path) and not extra.get("nogit")
    remote = ""
    if repo and (path / ".git" / "config").is_file():
        m = re.search(r'\[remote "origin"\][^\[]*?url\s*=\s*(\S+)', (path / ".git" / "config").read_text(encoding="utf-8", errors="replace"))
        remote = m.group(1) if m else ""
    return {"id": app_id, "folder": name if app_id.startswith("vm/") else str(extra.get("media", path)), "title": title, "kind": kind,
            "author": extra.get("author", "claude"), "subject": extra.get("subject"), "note": extra.get("note"),
            "media": "media" in extra, "path": str(path), "updated": updated(app),
            "md": md.name if md else None, "url": extra.get("url", url), "git": repo,
            "preview": (web_root(app) / "index.html").is_file(), "export": can_export(app), "design": (path / "design.json").is_file(),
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
        if u.path == "/design.html":
            return self.send(200, (HERE / "design.html").read_bytes(), "text/html; charset=utf-8")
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
        if u.path.startswith("/export/"):
            app = find(unquote(u.path[len("/export/"):]))
            if not app or not can_export(app):
                return self.send(404, {"error": "這個 app 不能匯出"})
            name, data, ctype = export(app)
            self.send_response(200)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Disposition", f"attachment; filename*=UTF-8''{quote(name, safe='')}")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return
        if u.path.startswith("/peek/"):
            return self.peek(unquote(u.path[len("/peek/"):]))
        if u.path.startswith("/media/"):
            app = find(unquote(u.path[len("/media/"):]))
            if not app or "media" not in app[4] or not Path(app[4]["media"]).is_file():
                return self.send(404, {"error": "找不到影片檔"})
            return self.media(Path(app[4]["media"]))
        if u.path == "/api/recent":
            return self.send(200, {"items": recent(float(q.get("days", 3)))})
        if u.path.startswith("/thumb/"):
            item = recent_cache.get(u.path[len("/thumb/"):])
            if not item or not Path(item["path"]).is_file():
                return self.send(404, {"error": "找不到檔案"})
            return self.media(Path(item["path"]))
        if u.path == "/api/apps":
            meta, last = load_meta(), last_sessions()
            items = [dict(info(a), last=last.get(str(a[2]).lower()), **meta.get(a[0], {})) for a in scan()]
            ignored = meta.get("_ignored", [])
            return self.send(200, {"apps": items, "options": meta.get("_options", {}),
                                   "unregistered": unregistered(ignored), "ignored": ignored})
        app = find(q.get("id", ""))
        if u.path in ("/api/md", "/api/status", "/api/design") and not app:
            return self.send(404, {"error": "找不到這個 app"})
        if u.path == "/api/md":
            md = md_file(app[2])
            if not md:
                return self.send(404, {"error": "沒有 .md 檔"})
            return self.send(200, {"name": md.name, "path": str(md), "text": read_text(md)})
        if u.path == "/api/design":
            f = app[2] / "design.json"
            data = json.loads(f.read_text(encoding="utf-8")) if f.is_file() else None
            return self.send(200, {"title": info(app)["title"], "path": str(f), "design": data})
        if u.path == "/api/status":
            if not info(app)["git"]:
                return self.send(400, {"error": "不是 git repo"})
            return self.send(200, status(app[2]))
        self.send(404, {"error": "not found"})

    def preview(self, rest, query):
        kind, _, rest = rest.partition("/")
        name, slash, sub = rest.partition("/")
        app = find(f"{kind}/{name}")
        if not app or not (web_root(app) / "index.html").is_file():
            return self.send(404, {"error": "這個 app 沒有 index.html"})
        if not slash:
            self.send_response(301)
            self.send_header("Location", f"/preview/{quote(kind)}/{quote(name)}/" + (f"?{query}" if query else ""))
            self.end_headers()
            return
        self.serve_dir(web_root(app), sub)

    def peek(self, rest):
        key, slash, sub = rest.partition("/")
        c = next((c for c in unregistered(load_meta().get("_ignored", [])) if c["key"] == key), None)
        if not c:
            return self.send(404, {"error": "找不到這個資料夾"})
        if not slash:
            self.send_response(301)
            self.send_header("Location", f"/peek/{key}/")
            self.end_headers()
            return
        self.serve_dir(Path(c["path"]) / c["web"], sub)

    def media(self, f):
        size = f.stat().st_size
        start, end = 0, size - 1
        m = re.match(r"bytes=(\d*)-(\d*)", self.headers.get("Range") or "")
        if m and (m.group(1) or m.group(2)):
            if m.group(1):
                start = int(m.group(1))
                end = min(int(m.group(2)), size - 1) if m.group(2) else size - 1
            else:
                start = max(size - int(m.group(2)), 0)
        self.send_response(206 if m else 200)
        self.send_header("Content-Type", mimetypes.guess_type(f.name)[0] or "application/octet-stream")
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(end - start + 1))
        if m:
            self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
        self.end_headers()
        with f.open("rb") as fh:
            fh.seek(start)
            left = end - start + 1
            try:
                while left > 0:
                    chunk = fh.read(min(1 << 20, left))
                    if not chunk:
                        break
                    self.wfile.write(chunk)
                    left -= len(chunk)
            except (ConnectionError, OSError):
                pass

    def serve_dir(self, root, sub):
        root = root.resolve()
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
        if self.path == "/api/options":
            opts = {k: [str(x).strip() for x in body.get(k, []) if str(x).strip()]
                    for k in ("kinds", "subjects", "authors", "topics", "levels") if isinstance(body.get(k), list)}
            meta = load_meta()
            meta["_options"] = opts
            save_meta(meta)
            return self.send(200, {"ok": True})
        if self.path == "/api/add":
            item = recent_cache.get(str(body.get("key", "")))
            name = str(body.get("name", "")).strip()
            if not item or not name:
                return self.send(400, {"error": "找不到檔案或沒有名稱"})
            f = Path(item["path"])
            if item["temp"]:
                dest = AIA / "images"
                dest.mkdir(exist_ok=True)
                target = dest / f.name
                if not target.exists():
                    shutil.copy2(f, target)
                f = target
            meta = load_meta()
            added = meta.setdefault("_added", [])
            if any(Path(d["media"]) == f for d in added):
                return self.send(400, {"error": "已經加入過了"})
            added.append({"id": f"added/{peek_key(f)}", "name": name, "media": str(f), "kind": item["type"],
                          "author": item["author"], "subject": str(body.get("subject") or "") or None})
            save_meta(meta)
            return self.send(200, {"ok": True, "path": str(f)})
        if self.path == "/api/ignore":
            folder = str(body.get("folder", ""))
            if not folder or (body.get("ignore") and not Path(folder).exists()):
                return self.send(400, {"error": "資料夾不存在"})
            meta = load_meta()
            ignored = [f for f in meta.get("_ignored", []) if f != folder]
            if body.get("ignore"):
                ignored.append(folder)
            meta["_ignored"] = sorted(ignored)
            save_meta(meta)
            return self.send(200, {"ok": True})
        app = find(body.get("id", ""))
        if not app:
            return self.send(404, {"error": "找不到這個 app"})
        if self.path == "/api/meta":
            meta = load_meta()
            cur = meta.get(app[0], {})
            for k in ("topics", "levels"):
                if k in body:
                    cur[k] = [str(x) for x in body[k]]
            for k in ("kind", "subject", "author"):
                if k in body:
                    cur[k] = str(body[k] or "")
            meta[app[0]] = cur
            save_meta(meta)
            return self.send(200, {"ok": True})
        if self.path == "/api/agy":
            if not Path(AGY).is_file():
                return self.send(500, {"error": "找不到 agy（Antigravity CLI）"})
            subprocess.Popen(["powershell.exe", "-NoExit", "-Command", f"& '{AGY}'"], cwd=app[2],
                             creationflags=getattr(subprocess, "CREATE_NEW_CONSOLE", 0))
            return self.send(200, {"ok": True})
        if self.path == "/api/design":
            d = body.get("design")
            if not isinstance(d, dict):
                return self.send(400, {"error": "格式錯誤"})
            (app[2] / "design.json").write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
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
    print(f"數位創作管理平台：{url}  (Ctrl+C 結束)")
    if "--no-browser" not in sys.argv:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
