# App 設計發展平台（app-studio）

列出 `C:\Claude\View Maker` 所有小模組 app 與平台類 app 的資料庫：名稱、.md 檢視、在 Claude 開對話、主題與年段標籤、commit/push。給老師自己管理 app 用，不是課堂 app。

- 線上：<https://tygermath.github.io/app-studio/>（靜態頁只顯示「請啟動本機伺服器」）
- repo：`Tygermath/app-studio`（公開，GitHub Pages）
- 結構：`server.py`（Python 標準函式庫，綁 `127.0.0.1:8792`）＋ `index.html`（單檔，無依賴）＋ `start.cmd`。標籤存在 `meta.json`（key 如 `vm/make-him`、`platform/way-finder`）。
- 語言：只有中文。
- 開機自動啟動：`%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\App 設計發展平台.lnk`，用 `pythonw.exe "…\server.py" --no-browser` 在背景執行（無視窗），2026-12-07 依使用者同意建立。改了 server.py 要重啟：結束 `pythonw` 的 server.py 程序後再執行該捷徑。結束時要比對完整路徑 `C:\Claude\View Maker\app-studio\server.py`：`C:\Antigravity\app-studio`（8793）與 `C:\ChatGPT\app-studio`（8794）也是 `pythonw … app-studio\server.py`，各有自己的開機捷徑，不要一起關掉。server.py 關閉 `allow_reuse_address`，避免 Windows 上重複綁定同一個 port；已在執行時再啟動會直接打開瀏覽器後結束。呼叫 git 時加 `CREATE_NO_WINDOW`（pythonw 下否則每個 git 指令都會閃黑色視窗）；remote 直接讀 `.git/config`，不跑 git。GitHub Pages 版只顯示「前往本機平台」連結與啟動說明。
- 預覽：`View Maker/.claude/launch.json` 的 `app-studio`（port 8792）；或雙擊 `start.cmd`。

## 機制與限制
- app 清單：掃描 `View Maker` 底下有 `.git` 或 `CLAUDE.md` 的子資料夾，加上 `server.py` 裡 `PLATFORMS` 的平台路徑（三大平台、知識庫搜尋 `C:\Claude\knowledge management`、Evaluation 學期成績 `C:\Claude\evaluation`〔8796，`server.py`；公開網站是線上學生端的 Apps Script `/exec` 網址，2026-12-17 加入〕）。View Maker 以外新發展的 app 都要加進 `PLATFORMS`（規則見 `C:\Claude\CLAUDE.md`「App 資料庫」）。.md 依序找 `CLAUDE.md`、`README.md`、`SPEC.md`。
- 連結：每列顯示「測試網站」「公開網站」「repo」。小模組沒有的就不顯示；平台類一律顯示三個，沒有的顯示灰色「（無）」。平台的連結寫在 `PLATFORMS` 每列第 4 欄的 dict：`test`（本機測試網址）、`start`（`(port, [python 參數, …])`：有寫的話「測試網站」連到 `/launch/<id>`，server.py 發現該 port 沒在聽就用 python.exe 在背景〔`CREATE_NO_WINDOW`〕依序執行，前面的等跑完、最後一個常駐，等 port 開了再轉址；伺服器關掉 app-studio 也不會跟著停）、`test_hint`（沒有 `start` 時的滑鼠提示，例如要先手動啟動什麼）、`url`（公開網站）、`repo`；沒寫 `test` 而根目錄有 `index.html` 就用 `/preview/`，沒寫 `url`／`repo` 就和小模組一樣從 .md 與 `.git/config` 抓。新增平台時要把這三項查清楚寫進去。
- 「在 Claude 開對話」：`claude://code/new?folder=<路徑>`，由 Claude Desktop 處理，開新的 Code 草稿（不自動送出）。這個 `folder` 參數不在官方文件（文件只列 SSH 的 `ssh_host`／`ssh_folder`），是從 Desktop 程式中找到的，2026-12-07 使用者確認可用（新草稿會自動選好資料夾），Desktop 更新後可能失效；備案是「複製指令」（`cd "<路徑>"; claude`，Claude Code CLI 已於 2026-12-07 用官方原生安裝程式裝在 `%USERPROFILE%\.local\bin\claude.exe` 並加入使用者 PATH，第一次執行需登入）。官方的 `claude-cli://open?cwd=` 會開終端機版，且要先在 CLI 送出過一次訊息才會註冊。
- 「繼續上次對話」：server.py 讀 `%APPDATA%\Claude\claude-code-sessions\*\*\local_*.json`（Desktop 的本機紀錄，非官方格式），依 `cwd`（不分大小寫）取 `lastActivityAt` 最新、`isArchived` 為 false 的對話，按鈕連到 `claude://claude.ai/epitaxy/<sessionId>`。只看工作目錄，所以在 Archimedes 資料夾開的、做別的事的對話也會算成 Archimedes 的。該資料夾沒有未封存的 Desktop 對話就不顯示按鈕。Desktop 改格式時可能失效。
- 測試網站：`/preview/<id>/`（例 `/preview/vm/make-him/`）由 server.py 直接提供該資料夾的檔案（有 `index.html` 才顯示），改完重新整理即可看到，不必 push。擋掉 `..` 與 `.git`。所有預覽共用 127.0.0.1:8792 這個 origin，localStorage 也共用。測試網站改用 `PLATFORMS` 的 `test`。所有平台的 `test` 一律是本機網址（2026-12-18 老師決定：測試網站全部地端，需要時由「測試網站」按鈕自動啟動對應的本機伺服器）。Fluency Builder → 8770（先跑 `make_test.py` 建 `test-local/index.html`〔假資料庫的測試頁〕，再用 `http.server` 提供）、Assessment → 8790（已地端化：先跑 `make_local.py`，再由 `serve_local.py` 提供本機編輯頁，讀寫 `data/`）、Way Finder → 8788（已地端化：先跑 `make_local.py` 建 `local/index.html`，再由 `serve_local.py` 提供真正的本機編輯頁，讀寫 `data/`；本機 Reader 在 `/reader/`）。Fluency Builder 目前仍是假資料測試頁，地端化後（見 `C:\Claude\HANDOFF.md` 第 3 項）要比照 Way Finder、Assessment 換成真正的本機編輯頁。Assessment 沒有公開網頁，所以「公開網站」留空。其餘有 `start` 的會自動啟動：知識庫搜尋（8765，`server.py --no-browser`）、Math Meditation（8771，先跑 `admin/build.py` 再 `admin/serve.py`〔本機伺服器，管理員版每次存檔直接寫進 `skills-custom.js`〕，打開的是管理員版 `admin/admin.html`，可編輯技巧；學生版在同一個 port 的根目錄）、Evaluation（8796，`server.py`）。2026-12-15 起每次按「測試網站」都會先重跑建置步驟（`start` 除了最後一個以外的指令），伺服器已在跑也一樣，所以看到的一定是最新的建置。
- 列表載入時取得每個 repo 的狀態（未 commit 檔案數、未 push commit 數），可用「有改動」篩選；勾「加入批次」後按「批次 commit / push」，每個 app 的所有變更用同一則訊息 commit 再 push，依序執行並顯示各自的結果。
- commit/push：網頁不能直接跑 git，由本機 `server.py` 代跑。只 commit 勾選的檔案（`git add -A -- 檔案` 後 `git commit -- 檔案`），push 沿用該 repo 的 git 認證。安全：只綁 127.0.0.1、檢查 Host／Origin、POST 必須是 JSON，避免其他網站觸發。
- 2026-12-15 起五個平台都是 git repo（老師決定全部用 GitHub 管理）：Fluency Builder → `Tygermath/fluency-builder`（私人，只收原始碼；公開網站是另一個 repo `imitate-and-practice-reader`）、Assessment → `Tygermath/assessment`（私人）、Way Finder → `Tygermath/way-finder`（私人；公開網站是 `reader/` 裡的公開 repo `way-finder-reader`）、知識庫搜尋 → `Tygermath/knowledge-search`（私人）、Math Meditation → `mathmeditation`（公開）。所以平台也能用 commit/push 與批次。

## 維護
- 每完成一件事，把新慣例、決定與待辦寫進本檔，刪掉已完成的待辦。
- 在本資料夾 commit/push（`main`），GitHub Pages 會自動更新。
- 改完先在瀏覽器實際打開確認，再推送。

## 待辦
- （目前沒有）
