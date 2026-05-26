# 任務管理 RESTful API（第 3 次小考）

**學號：3B217063** · 1142 Web程式設計 — 使用 Flask 與 SQLite 實作的任務（Task）增刪查改 RESTful API。

## 專案結構

```
3B217063q3/
├── run.cmd
├── requirements.txt
├── tasks.db
├── app.py
├── test.cmd
├── README.md
├── LICENSE
├── .gitignore
└── logs/
    └── error.log          # 執行時自動產生
```

## 進入專案目錄

```cmd
cd /d f:\Downloads\WebDesignHW3\3B217063q3
```

## 環境設定

1. 建立虛擬環境：`python -m venv env`
2. 啟動虛擬環境：`env\Scripts\activate`
3. 升級 pip 並安裝套件：
   ```cmd
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```

> 本專案已預先建立 `env/` 並安裝套件，可直接執行 `run.cmd`。

## 執行方式

以系統管理員身分執行 `run.cmd`（port 80 可能需要管理員權限），伺服器會綁定 `0.0.0.0:80`。

瀏覽器或 API 客戶端可使用本機 IP 存取，例如：`http://192.168.x.x/api/tasks`

## API 端點

| 方法 | 路徑 | 說明 |
|------|------|------|
| GET | `/api/tasks` | 取得所有任務 |
| GET | `/api/tasks/<id>` | 取得單一任務 |
| POST | `/api/tasks` | 新增任務 |
| PUT | `/api/tasks/<id>` | 全量更新任務 |
| DELETE | `/api/tasks/<id>` | 刪除任務 |

## 測試

先啟動伺服器，再執行 `test.cmd` 或使用作業說明中的 cURL 指令驗證。

## 授權

MIT License — 詳見 [LICENSE](LICENSE)
