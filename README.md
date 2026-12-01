# 卑南族文化綜合平台｜統一工程管理中心

本儲存庫是新一輪全站升級的持久化工程規格、施工佇列、驗收及發布紀錄中心，非網站程式碼儲存庫。多對話獨立規劃，單一自動化工程總控統一施工。

## 排程讀取入口
- `registry.json`：工程登錄表與狀態。
- `projects/DSU-V1.0/PLAN.md`：本對話完整工程規劃（以文字化技術規格保存示意）。
- `projects/DSU-V1.0/tasks.json`：DSU01–DSU96 逐項機器可讀任務、相依及驗收索引。
- `projects/DSU-V1.0/ACCEPTANCE.md`：全量驗收條件。
- `projects/DSU-V1.0/STATUS.md`：實際進度、限制、補充指示及交接。
- `projects/DSU-V1.0/references/`：兩份使用者提供的完整規範。
- `projects/DSU-V1.0/bob-catalog-index.json`：九站逐項索引。
- `ORCHESTRATOR.md`：排程施工、互斥鎖與驗收治理。

以 Git commit 為持久化版本。讀取 registry 後，必須讀取完整 PLAN、ACCEPTANCE、STATUS 與 references，不可只讀摘要或 tasks.json。登錄不代表授權施工或正式發布；以實際授權及部署鎖為準。不提交密鑰、登入憑證、私人資料或主機操作秘密。本 repository 目前為公開，任何敏感資料不得寫入。

工程 DSU V1.0：DSU01–DSU96；關聯 NAD01–NAD28、PDS V5 及後續版本、RIF、UI01–UI119、FIX01–FIX20。其他工程的實際規格和進度需另行匯入，不可推定已存在或已完成。
