# 數位創作設計發展平台（app-studio）

小模組 app（`C:\Claude\View Maker` 資料夾）與三大平台（Fluency Builder、View Maker、Way Finder）的資料庫：檢視各 app 的 `CLAUDE.md`、在 Claude Desktop 該資料夾開新對話、標記主題與年段、在本機測試網站試用各 app，累積修改後再單一或批次 commit 並 push 到 GitHub。

**線上版:** <https://tygermath.github.io/app-studio/>（只有說明，資料需要本機伺服器）

## 怎麼打開

雙擊 `start.cmd`，或在 PowerShell 執行：

```powershell
python "C:\Claude\View Maker\app-studio\server.py"
```

瀏覽器會打開 <http://127.0.0.1:8792/>。這台電腦已設定登入 Windows 時自動在背景啟動，平常直接打開 <http://127.0.0.1:8792/> 即可。只需要 Python 3 標準函式庫與 git。
