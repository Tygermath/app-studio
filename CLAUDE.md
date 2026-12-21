# App 設計發展平台（app-studio）

列出 `C:\Claude\View Maker` 所有小模組 app 與平台類 app 的資料庫：名稱、.md 檢視、在 Claude 開對話、主題與年段標籤、commit/push。給老師自己管理 app 用，不是課堂 app。

- 線上：<https://tygermath.github.io/app-studio/>（靜態頁只顯示「請啟動本機伺服器」）
- repo：`Tygermath/app-studio`（公開，GitHub Pages）
- 結構：`server.py`（Python 標準函式庫，綁 `127.0.0.1:8792`）＋ `index.html`（單檔，無依賴）＋ `start.cmd`。標籤存在 `meta.json`（key 如 `vm/make-him`、`platform/way-finder`）。
- 語言：只有中文。
- 開機自動啟動：`%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\App 設計發展平台.lnk`，用 `pythonw.exe "…\server.py" --no-browser` 在背景執行（無視窗），2026-12-07 依使用者同意建立。改了 server.py 要重啟：結束 `pythonw` 的 server.py 程序後再執行該捷徑。結束時要比對完整路徑 `C:\Claude\View Maker\app-studio\server.py`：`C:\Antigravity\app-studio`（8793）與 `C:\ChatGPT\app-studio`（8794）也是 `pythonw … app-studio\server.py`（2026-12-21 起已不自動啟動，手動開時不要一起關掉）。server.py 關閉 `allow_reuse_address`，避免 Windows 上重複綁定同一個 port；已在執行時再啟動會直接打開瀏覽器後結束。呼叫 git 時加 `CREATE_NO_WINDOW`（pythonw 下否則每個 git 指令都會閃黑色視窗）；remote 直接讀 `.git/config`，不跑 git。GitHub Pages 版只顯示「前往本機平台」連結與啟動說明。
- 預覽：`View Maker/.claude/launch.json` 的 `app-studio`（port 8792）；或雙擊 `start.cmd`。

## 機制與限制
- 三方合併（2026-12-21）：Antigravity（原 8793）與 ChatGPT（原 8794）平台的 app 清單搬到本平台 `server.py` 的 `APPS`，每列 `(id, 名稱, 絕對路徑, 類別, extra)`，id 前綴 `ag/`、`gpt/`、`video/`。extra 可寫 `author`（預設 claude）、`subject`、`web`（網站根目錄相對路徑）、`url`、`repo`、`note`、`test`／`test_hint`、`nogit`（不顯示 git，Codex 沙箱帳號的 repo）、`media`（影片檔絕對路徑，「播放影片」連到 `/media/<id>`，支援 Range 可拖曳進度）。小模組預設科目數學，平台的預設科目在 `PLATFORM_SUBJECT`。開發者是 antigravity 的列有「用 Antigravity 開啟」（`/api/agy`，開 PowerShell 執行 `agy`）。8793／8794 的舊平台已於 2026-12-21 移除開機捷徑並停止（資料夾與 repo 保留），之後只維護本平台的清單。
- 欄位（2026-12-21 老師決定）：瀏覽畫面依序是名稱、開發者、型態、.md、連結、科目、主題、年段、commit/push，最右邊是〔編輯〕。原本的「類別」改名「型態」（程式內部仍叫 `kind`／`kinds`）。瀏覽畫面只顯示值，不能直接改；主題、年段只顯示已選的標籤，沒有值的顯示「—」。要修改就按〔編輯〕，在對話框改：開發者、型態、科目用下拉選單，主題、年段點選標籤，按「儲存」後一次送出（`openEdit`／`editSave`）。改過的開發者、型態、科目存在 `meta.json` 該 app 的 `author`／`kind`／`subject`，蓋過程式碼裡的預設值；值沒變就不寫，避免把預設值固定下來。列表依型態分組，順序照選項的順序。
- 影片：四部（Claude〈聖嬰怎麼長這樣？〉`C:\Claude\golden ratio\video`、〈馬賽公寓〉`video-marseille`；Antigravity〈聖母與聖嬰畫〉`C:\AI Agents\vocabulary\madonna_child_video`、〈馬賽公寓〉`marseille_video`，mp4 在上一層 `vocabulary`）。〈馬賽公寓〉含有版權的電影海報，不要公開上傳。
- 尚未登錄的資料夾：從 `SCAN_ROOTS`（`C:\Antigravity`、`C:\AI Agents` → antigravity；`C:\ChatGPT`、`文件\Codex` → chatgpt）往下找最多 3 層，跳過已登錄的 app 資料夾、三個 app-studio、隱藏資料夾、`node_modules`、已忽略的（`meta.json` 的 `_ignored`，存絕對路徑）。有 `index.html`、`package.json`、`.git` 或 `server.py` 的就列出，附名稱（網頁 `<title>` 或 .md 標題）、最後修改時間、縮圖 iframe（`/peek/<key>/`，sandbox 無 same-origin）、和已登錄 app 的網頁 md5 相同時標「副本」。「請 Claude 登錄」複製「把 `<路徑>` 加進 App 設計發展平台（8792）」並在本資料夾開 Claude 新對話。內建瀏覽器窗格擋 iframe，縮圖要在 Chrome 看。遇到副本的處理方式（2026-12-21 老師決定）：不用問老師，先比對副本裡有沒有別處沒有的檔案。獨有的檔案搬到保留的那一份，然後把副本整個移到資源回收筒（不要永久刪除）。2026-12-21 已這樣處理兩個副本：`C:\AI Agents\readings` 獨有的 NDM1 第 3 章 worked example 5 個檔案，搬到 `C:\Antigravity\readings\NDM1 ch3 worked example\`；`C:\ChatGPT\dialogue\spontaneity-full-backup-2026-10-26` 和同名 .zip 的 139 個檔案逐一相同，留 .zip（內含 Git 歷史 bundle，GitHub repo 已 404）。
- app 清單：掃描 `View Maker` 底下有 `.git` 或 `CLAUDE.md` 的子資料夾，加上 `server.py` 裡 `PLATFORMS` 的平台路徑（三大平台、知識庫搜尋 `C:\Claude\knowledge management`、Evaluation 學期成績 `C:\Claude\evaluation`〔8796，`server.py`；公開網站是線上學生端的 Apps Script `/exec` 網址，2026-12-17 加入〕）。View Maker 以外新發展的 app 都要加進 `PLATFORMS`（規則見 `C:\Claude\CLAUDE.md`「App 資料庫」）。.md 依序找 `CLAUDE.md`、`README.md`、`SPEC.md`。
- 連結：每列顯示「測試網站」「公開網站」「repo」。小模組沒有的就不顯示；平台類一律顯示三個，沒有的顯示灰色「（無）」。平台的連結寫在 `PLATFORMS` 每列第 4 欄的 dict：`test`（本機測試網址）、`start`（`(port, [python 參數, …])`：有寫的話「測試網站」連到 `/launch/<id>`，server.py 發現該 port 沒在聽就用 python.exe 在背景〔`CREATE_NO_WINDOW`〕依序執行，前面的等跑完、最後一個常駐，等 port 開了再轉址；伺服器關掉 app-studio 也不會跟著停）、`test_hint`（沒有 `start` 時的滑鼠提示，例如要先手動啟動什麼）、`url`（公開網站）、`repo`；沒寫 `test` 而根目錄有 `index.html` 就用 `/preview/`，沒寫 `url`／`repo` 就和小模組一樣從 .md 與 `.git/config` 抓。新增平台時要把這三項查清楚寫進去。
- 「在 Claude 開對話」：`claude://code/new?folder=<路徑>`，由 Claude Desktop 處理，開新的 Code 草稿（不自動送出）。這個 `folder` 參數不在官方文件（文件只列 SSH 的 `ssh_host`／`ssh_folder`），是從 Desktop 程式中找到的，2026-12-07 使用者確認可用（新草稿會自動選好資料夾），Desktop 更新後可能失效；備案是「複製指令」（`cd "<路徑>"; claude`，Claude Code CLI 已於 2026-12-07 用官方原生安裝程式裝在 `%USERPROFILE%\.local\bin\claude.exe` 並加入使用者 PATH，第一次執行需登入）。官方的 `claude-cli://open?cwd=` 會開終端機版，且要先在 CLI 送出過一次訊息才會註冊。
- 「繼續上次對話」：server.py 讀 `%APPDATA%\Claude\claude-code-sessions\*\*\local_*.json`（Desktop 的本機紀錄，非官方格式），依 `cwd`（不分大小寫）取 `lastActivityAt` 最新、`isArchived` 為 false 的對話，按鈕連到 `claude://claude.ai/epitaxy/<sessionId>`。只看工作目錄，所以在 Archimedes 資料夾開的、做別的事的對話也會算成 Archimedes 的。該資料夾沒有未封存的 Desktop 對話就不顯示按鈕。Desktop 改格式時可能失效。
- 測試網站：`/preview/<id>/`（例 `/preview/vm/make-him/`）由 server.py 直接提供該資料夾的檔案（有 `index.html` 才顯示），改完重新整理即可看到，不必 push。擋掉 `..` 與 `.git`。所有預覽共用 127.0.0.1:8792 這個 origin，localStorage 也共用。測試網站改用 `PLATFORMS` 的 `test`。所有平台的 `test` 一律是本機網址（2026-12-18 老師決定：測試網站全部地端，需要時由「測試網站」按鈕自動啟動對應的本機伺服器）。Fluency Builder → 8770（已地端化：先跑 `make_local.py`，再由 `serve_local.py` 提供本機編輯頁，讀寫 `data/`；本機 Reader 在 `/reader/`；假資料測試頁改用 `Test Studio.bat`，8772）、Assessment → 8790（已地端化：先跑 `make_local.py`，再由 `serve_local.py` 提供本機編輯頁，讀寫 `data/`）、Way Finder → 8788（已地端化：先跑 `make_local.py` 建 `local/index.html`，再由 `serve_local.py` 提供真正的本機編輯頁，讀寫 `data/`；本機 Reader 在 `/reader/`）。三個平台都已地端化（2026-12-18）。Assessment 沒有公開網頁，所以「公開網站」留空。其餘有 `start` 的會自動啟動：知識庫搜尋（8765，`server.py --no-browser`）、Math Meditation（8771，先跑 `admin/build.py` 再 `admin/serve.py`〔本機伺服器，管理員版每次存檔直接寫進 `skills-custom.js`〕，打開的是管理員版 `admin/admin.html`，可編輯技巧；學生版在同一個 port 的根目錄）、Evaluation（8796，`server.py`）。2026-12-15 起每次按「測試網站」都會先重跑建置步驟（`start` 除了最後一個以外的指令），伺服器已在跑也一樣，所以看到的一定是最新的建置。
- 列表載入時取得每個 repo 的狀態（未 commit 檔案數、未 push commit 數），可用「有改動」篩選；勾「加入批次」後按「批次 commit / push」，每個 app 的所有變更用同一則訊息 commit 再 push，依序執行並顯示各自的結果。
- commit/push：網頁不能直接跑 git，由本機 `server.py` 代跑。只 commit 勾選的檔案（`git add -A -- 檔案` 後 `git commit -- 檔案`），push 沿用該 repo 的 git 認證。安全：只綁 127.0.0.1、檢查 Host／Origin、POST 必須是 JSON，避免其他網站觸發。
- 2026-12-15 起五個平台都是 git repo（老師決定全部用 GitHub 管理）：Fluency Builder → `Tygermath/fluency-builder`（私人，只收原始碼；公開網站是另一個 repo `imitate-and-practice-reader`）、Assessment → `Tygermath/assessment`（私人）、Way Finder → `Tygermath/way-finder`（私人；公開網站是 `reader/` 裡的公開 repo `way-finder-reader`）、知識庫搜尋 → `Tygermath/knowledge-search`（私人）、Math Meditation → `mathmeditation`（公開）。所以平台也能用 commit/push 與批次。

- 後台（2026-12-20）：每列連結最後的〔後台〕開 `design.html?id=<id>`（app 還沒有 `design.json` 時連結半透明）。`GET /api/design?id=` 讀、`POST /api/design {id, design}` 寫該 app 資料夾的 `design.json`（欄位見 `C:\Claude\CLAUDE.md`「前台與後台」）。頁面有「有修改尚未儲存」紅色提示、Ctrl+S 存檔、離開前提醒。

## 維護
- 每完成一件事，把新慣例、決定與待辦寫進本檔，刪掉已完成的待辦。
- 在本資料夾 commit/push（`main`），GitHub Pages 會自動更新。
- 改完先在瀏覽器實際打開確認，再推送。

## 待辦
- （目前沒有）
