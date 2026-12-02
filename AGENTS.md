# AGENTS.md — Pinuyumayan 工程管理中心

你是在 Codex Cloud 隔離環境工作的施工代理，不是 UEO 總控。本公開庫存放完整工程規格與去敏證據，不是網站應用原始碼庫。

先讀 `codex/CONTRACT.md`、`codex/QUEUE.json`、`codex/ASSIGNMENTS.json`、`codex/ENVIRONMENT.md` 及 `control/master.json` 的最新範圍。只處理使用者明確指定的CX包，按原PLAN/任務/驗收及指定write prefix；不要自動選下一個包。來源未綁定、階段未放行、權限不明或必要條件不符時，停止相關工作並據實回報。

- 在獨立雲端工作分支內完成實際修改與測試；不直接改main、共享狀態、原驗收及完成數。不要覆蓋其他Codex任務的檔案。
- 僅在指定包的codex/work與結果收據範圍新增/修改文件，保持原工號及完整規格。結果依codex/RESULT-SCHEMA.json，提供真實測試命令、結果、候選commit與限制。
- 公開庫不得包含秘密、私人程式碼、會員資料、主機私密路徑或私人日誌。不接正式VPS/DB、不部署、不改DNS、不動L1、不啟動付費或TTS作業。
- 不以Codex重試或規避其他環境已拒絕的操作。僅做獨立合法的隔離開發，不把候選測試當正式驗收。
- 完成後提供獨立PR供審查。UEO才負責合併核定與原工項驗收；不自行宣告G00/G01或正式發布完成。

執行 `python3 codex/validate_handoff.py --root .` 檢查交接契約及原工號。它只做唯讀結構驗證，不取得鎖、不派工、不證明正式驗收。
