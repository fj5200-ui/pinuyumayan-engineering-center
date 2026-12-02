# Codex Cloud × UEO 工程交接契約 V1.0

## 1. 分工與來源
本庫為公開工程管理中心，不是正式網站原始碼庫。Codex Cloud 只處理已明確指派、可合法在隔離雲端執行的程式及文件工作。UEO 是唯一工程總控，負責實際VPS調度、寫入鎖、合併核定、正式驗收與發布。使用者可從手機開啟已發布的Codex雲端環境，逐個派發交接包。四個CODEX角色是分工範本，不是四個已啟動的代理。初始最多3個互不衝突的雲端工作，受實際使用額度與環境能力限制。

讀取最新版 registry.json、MASTER-CONTROL.md、ORCHESTRATOR.md、control/master.json、control/G00-MULTILANE-DISPATCH.json、control/G00-ISSUE-DISPOSITION.json、control/CVE-GATE-SCOPE.json，以及任務原PLAN、tasks、驗收、references和依賴。每個CX交接包保留原project_id+task_id；禁止重編或縮減。以完整原規格和最新總控閘門為準，不把本交接包擴張為其他工程授權。

## 2. 派工與隔離
- 只執行使用者指定的一個CX ID。先讀codex/QUEUE.json、ASSIGNMENTS.json和本契約。核對該項目前狀態、source綁定、stage、原相依與任務描述。READY_MANUAL不表示已執行或完整原工項可結案。WAIT_SOURCE/HOLD_STAGE不得自行展開。
- 每個工作使用獨立雲端任務及獨立分支；建議分支名依QUEUE。若已有其他任務佔用該分支或未知來源，停止並回報；不可搶佔、force push、覆蓋他人或直接合併main。雲端環境若自動建立工作分支，記錄實際分支名，確保不共用writer。禁止提交至其他庫或其他包路徑。
- 管理庫初始交接包僅允許寫入其codex/work/<CX-ID>/及codex/results/<CX-ID>.json。原PLAN/tasks/ACCEPTANCE、registry、master、正式gate、排程及其他共享控制文件均只能讀取。新增測試以Python標準庫或環境既有工具及合成資料為優先；避免新付費服務。
- 不存取VPS、SSH、正式DB、真實會員資料、私人S3、主機配置、金鑰、憑證、Token；不安裝Codex CLI到VPS、不新增網路入口、不修改DNS、不部署、不執行TTS合成。公開庫絕不放私人程式碼或私密資訊。新私有源碼需使用者另行核准並建立實際合法環境綁定，不能把本庫當作已擁有的網站源碼。
- 已被工具安全檢查拒絕的操作，不得透過Codex重試、改寫、拆分、換工具或換環境規避；相關實際工項保留未驗/阻塞。只執行不同且獨立、已授權的隔離開發與測試。

## 3. 交付
每包交付可審查分支/PR、程式差異、確切測試命令、實際退出結果、原工號與證據覆蓋、缺失和風險。按codex/RESULT-SCHEMA.json寫去敏候選收據（不得將憑證或私人日誌寫入）。先提交實際程式及測試的commit，再記錄該候選commit SHA，之後提交收據；不要求收據自我引用其尚未存在的commit。沒有commit/測試就用null或相應未驗狀態，不能捏造。使用者確認PR的實際diff及範圍後再交UEO核驗。不得自合併main、直接標記原工項PASS或變更正式計數。

## 4. 總控接收
UEO讀取PR實際base/head、changed files、commit及去敏收據，確認來源、原工號、寫入邊界、獨立重驗、同一資源鎖及最新相依。收據不是授權或正式驗收。只有UEO在原完整適用驗收通過時可更新原工項；任何局部測試/Cloud pass都不等於正式發布。與現有G00多線總控共享的管理控制寫入由UEO序列執行。禁止重複派發相同正在進行的包。雲端任務實際狀態以使用者提供的真實任務/PR及驗證結果為準；未知時不假稱在跑。

## 5. 階段與例外
目前G00_ONLY，CVE範圍修正保留：掃描工具失效非隔離開發全局硬阻塞，實際風險仍需適用驗收。L1維持唯讀與既定合法升級模式限制；不得為Codex放寬正式安全、恢復舊排程、改變正式資料或提早派發G01/G02。原30工程2780有效工項904原驗收及8取消不增減。