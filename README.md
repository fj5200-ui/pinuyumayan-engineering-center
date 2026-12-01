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

## SCF V1.0｜全站共用框架全面升級

- `projects/SCF-V1.0/PLAN.md`：完整 12 節工程規劃、SCF01–SCF96、28 種共用能力、補充技術規範及施工批次。
- `projects/SCF-V1.0/tasks.json`：96 條逐項任務、相依及進度。
- `projects/SCF-V1.0/ACCEPTANCE.md`：原對話 49 條驗收及各節補充條件。
- `projects/SCF-V1.0/STATUS.md`：真實狀態、限制與接續規則。
- `projects/SCF-V1.0/references/`、`projects/SCF-V1.0/references.json`：兩份完整原文及雜湊核對；九站共用定位索引見 DSU 原索引，不繼承其驗收狀態。

SCF 以 RIF01–RIF20、PDS、NAD 為基礎，與 DSU 協同，框架運行與服務介接由 SCF 負責；設計與外觀由 DSU 負責。先從 SCF01–08 盤點，登錄不等同授權施工。

## HP V8.0｜首頁全面升級重構工程

- `projects/HP-V8.0/PLAN.md`：完整十二節、HP01–HP80、15 項首頁資訊架構、10 階段、7 批、20 類整併對象、15 種操作狀態及全部補充規格。
- `projects/HP-V8.0/tasks.json`：80 項機器可讀任務及初始相依／進度。
- `projects/HP-V8.0/ACCEPTANCE.md`：原對話 34 條全量驗收及各節附加驗收閘門。
- `projects/HP-V8.0/STATUS.md`：實際狀態及舊 H01–18 待核對、補充指示及交接。
- `projects/HP-V8.0/references/`、`projects/HP-V8.0/references.json`：原始兩份附件、雜湊核對及共用九站索引定位。

HP 先從 HP01–02 開始，依 DSU、SCF 與各業務模組契約整合，不重複施工。相對優先 3 是建議；登錄非正式站實作／部署授權。

## CE-R V1.0｜文化探索全量升級重構工程

- projects/CE-R-V1.0/PLAN.md：完整十節、CE-R01–CE-R64、八階段／八批、16 類頁面與介面、全部技術規格、20 類整併對象、17 類狀態及 54 條原驗收。
- projects/CE-R-V1.0/tasks.json：64 項機器可讀任務、相依、狀態與證據欄位。
- projects/CE-R-V1.0/ACCEPTANCE.md：54 條原清單及所有散列驗收閘門。
- projects/CE-R-V1.0/STATUS.md：真實狀態、原 CE01–CE24 待查驗、限制及交接。
- projects/CE-R-V1.0/references/、projects/CE-R-V1.0/references.json：兩份完整原附件、雜湊與九站共用索引定位。

先 CE-R01–06，依八批及實際相依性施工；相對優先 4 為登錄建議。文化探索負責文化內容與策展，跨模組功能接入全站服務，不重複施工。登錄不等同授權施工或正式發布。

## TMAP V1.0｜部落地圖新一輪全面升級

- `projects/TMAP-V1.0/PLAN.md`：完整十節、TMAP01–TMAP60、八階段／十批、全部技術規格及圖形示意文字化、10 類地圖分類、10 項詳細頁資訊、10 類 CMS 入口、8 項資料品質檢查、7 類動效時長、12 項效能目標、25 類整併候選、12 項去 AI 感及 10 項文案對照、56 條原驗收。
- `projects/TMAP-V1.0/tasks.json`：60 項機器可讀任務、批次、相依、狀態與證據欄位。
- `projects/TMAP-V1.0/ACCEPTANCE.md`：56 條原清單及全部散列驗收閘門。
- `projects/TMAP-V1.0/STATUS.md`：真實進度、既有部落地圖原工程編號待核對、限制及交接。
- `projects/TMAP-V1.0/references/`、`projects/TMAP-V1.0/references.json`：兩份完整原附件、雜湊及九站共用索引定位。

先 TMAP01，依原十批及真實相依施工；相對優先 5 為登錄建議。地圖與地理業務由 TMAP 負責，與 DSU、SCF、HP、CE-R、CMS、內容關聯、Cloudflare、會員及原生 App 協調，禁止重複施工；登錄不等同授權施工或正式發布。
