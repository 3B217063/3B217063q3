@echo off
REM 測試 API（預設 port 5000，若使用 run.cmd 請改為 port 80）
set BASE=http://127.0.0.1:5000

echo === 1. 取得所有任務 ===
curl -isS %BASE%/api/tasks
echo.

echo === 2. 取得 ID 為 1 的任務 ===
curl -isS %BASE%/api/tasks/1
echo.

echo === 3. 新增任務 ===
curl -isS -X POST %BASE%/api/tasks ^
  -H "Content-Type: application/json" ^
  -d "{\"title\":\"準備考試\",\"description\":\"複習 Flask API\"}"
echo.

echo === 4. 更新 ID 為 3 的任務 ===
curl -isS -X PUT %BASE%/api/tasks/3 ^
  -H "Content-Type: application/json" ^
  -d "{\"title\":\"準備考試 - 更新\",\"description\":\"加強練習\",\"done\":1}"
echo.

echo === 5. 刪除 ID 為 3 的任務 ===
curl -isS -X DELETE %BASE%/api/tasks/3
echo.

echo === 6. 嘗試取得已刪除的任務（預期 404）===
curl -isS %BASE%/api/tasks/3
echo.
