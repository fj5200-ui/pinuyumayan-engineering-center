> **歷史封存／停止工程總控用途（2026-12-03）**：使用者已廢止統一自動化工程總控、工程編號、階段管制及施工佇列。以下原始紀錄僅供歷史追溯，不是現行規劃、派工、執行或發布授權。各 VPS 專案依各自最新規劃獨立開發。舊排程已確認暫停；不得據此恢復總控。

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

## AV V6.0｜（06）影音典藏全面升級重構工程

- `projects/AV-V6.0/PLAN.md`：完整十一節、06-AV-01～06-AV-72、八階段／八批、桌面與手機版面、互動與播放器架構示意文字化、所有散列技術規格、21 類整併候選、10 種播放狀態、44 條原驗收。
- `projects/AV-V6.0/tasks.json`：72 項機器可讀任務、批次、初始相依及進度／證據欄位。
- `projects/AV-V6.0/ACCEPTANCE.md`：44 條原清單及各節附加驗收閘門。
- `projects/AV-V6.0/STATUS.md`：實際進度、AV01–AV30 待查驗、補充指示、限制及交接。
- `projects/AV-V6.0/references/`、`projects/AV-V6.0/references.json`：兩份完整原附件、雜湊及共用九站索引定位。

先 06-AV-01～08，優先原工程及基線核對；相對優先 6 為建議，依原八批、實際依賴及授權施工。影音專屬 CMS、封面播放／文字詳細頁、單一播放核心、來源及授權、分類、內容關聯、推薦隱私、字幕已取消等原要求不可縮減。登錄不等同施工或正式發布授權。

## LL V8.0｜（07）族語學習全面升級工程

- `projects/LL-V8.0/PLAN.md`：完整十九節、LLU01–LLU100、10 類工程、9 批、17 類邏輯頁面、8 類學習功能、四方言、全部技術規格及圖形與互動示意文字化、12 類整併候選、16 種狀態、8 組文案、6 類原驗收共 41 條。
- `projects/LL-V8.0/tasks.json`：100 項機器可讀任務、原批次、初始依賴、進度與證據欄位。
- `projects/LL-V8.0/ACCEPTANCE.md`：41 條原驗收與全部散列附加閘門。
- `projects/LL-V8.0/STATUS.md`：實際進度、LL01–LL36 待查驗、補充指示、限制與交接。
- `projects/LL-V8.0/references/`、`projects/LL-V8.0/references.json`：兩份完整原附件、雜湊與共用九站索引定位。

先 B01 現況盤點（不另編工程編號），核對歷史工程及基線，接續 LLU51–60 及其餘批次。相對優先 7 為匯出建議。四方言、詞典、課程、逐句 UI 播放器（非 FX193／大型波形）、連播預載、Kakarayan、音檔補齊與物件儲存、CMS、私人錄音、推薦與全部原要求均不可縮減。Android 需真實驗收；iOS 暫緩分列。登錄不等同施工或正式發布授權。

## EV V7.0｜（08）活動消息全面升級重構工程

- `projects/EV-V7.0/PLAN.md`：完整十一節、EV68–EV139、9 階段、七類介面、11 主頁區塊、15 詳情區塊、六種動效時間、六個狀態維度、三種報名模式、流程圖、8 類 CMS 入口、14 組欄位、10 個關聯節點、7 種統計、4+9 效能目標、23 類整併候選、11 項介面修正、13 邏輯實體、13 全站模組、10 項去 AI 感、8 組文案及原72條驗收；圖形與互動示意文字化保留。
- `projects/EV-V7.0/tasks.json`：72 項機器可讀任務、原階段、建議依賴、逐項驗收、進度及證據欄位。
- `projects/EV-V7.0/ACCEPTANCE.md`：72 條原驗收及所有散列附加閘門。
- `projects/EV-V7.0/STATUS.md`：真實進度、EV01–EV67/E01–E12 及歷史證據待核對、限制與交接。
- `projects/EV-V7.0/references/`、`projects/EV-V7.0/references.json`：兩份完整原附件、雜湊及共用九站索引定位。

先 EV68–73，核對原工程、現況、基線及隔離；相對優先 8 為匯出建議。資訊展示預設、外部報名不冒充成功、站內報名需主辦授權；完整活動/場次/報名、日曆、文化限制、CMS、跨模組關聯、真實狀態及所有原要求不可縮減。Android 實測，iOS 暫緩分列；登錄不等同施工或正式發布授權。

## NEWS V1.0｜（09）最新消息全面升級重構工程

- `projects/NEWS-V1.0/PLAN.md`：完整十九節、NEWS01–NEWS72、九類／八階段、主頁/詳頁/動效/CMS/發布及關聯示意文字化、全部技術規格、7 類分類、5 項推薦權重、10 欄位群組、23 類共用元件責任、14 類整併候選、20 種狀態、10 組文案及 32 項原驗收。
- `projects/NEWS-V1.0/tasks.json`：72 項機器可讀任務、原階段、初始依賴、逐項驗收及狀態/證據欄位。
- `projects/NEWS-V1.0/ACCEPTANCE.md`：原 32 項驗收、72 項逐項驗收映射及所有散列閘門。
- `projects/NEWS-V1.0/STATUS.md`：實際進度、舊工程原編號待核對、限制、補充指示及交接。
- `projects/NEWS-V1.0/references/`、`projects/NEWS-V1.0/references.json`：兩份原附件完整原文、雜湊及共用索引定位。

先 NEWS65，依八階段及實際相依施工；相對優先 9 為建議。NEWS 負責新聞、報導、公告及專屬 CMS，EV 負責活動業務；使用共用內容關聯與發布服務，不重複建置。登錄不等同授權施工、正式發布或新排程。


## IAM VNext｜（10）會員與身分認證全面升級工程

- `projects/IAM-VNext/PLAN.md`：完整十八節、IAM01–IAM90、10 類／10 階段／7 施工步驟、7 類資訊架構、3 版面示意、九站適用映射、7 種動效、SSO 及登入流程、10 狀態、7 SMTP 情境、14 安全參數、15 頭像情境及 7 尺寸、12 跨模組關聯、20 共用元件責任、15 整併候選、6 CMS 分類、4+14 效能與技術要求、10 文案及原 40 條驗收；圖形與互動示意文字化。
- `projects/IAM-VNext/tasks.json`：90 項機器可讀任務、批次、初始相依、逐項驗收及狀態與證據欄位。
- `projects/IAM-VNext/ACCEPTANCE.md`：原 40 條驗收、90 項逐項映射及全部散列附加閘門。
- `projects/IAM-VNext/STATUS.md`：實際狀態、歷史會員/SSO 原工號待核對、限制、補充指示及交接。
- `projects/IAM-VNext/references/`、`projects/IAM-VNext/references.json`：兩份原附件完整位元組、雜湊及共用九站索引定位。

先 IAM01–06，依七個原施工步驟與真實依賴；相對優先 10 為登錄建議。保留單一 SSO V3.2、統一會員 ID 及權限、既有 SMTP 輪替、敏感操作 1 小時、既有 OIDC 輪替及資料，依場景統一頭像；不得另建 IdP 或繞過驗證，Android 實測、iOS 暫緩分列；登錄不等同施工、正式發布或新排程授權。

## SOC VNext｜（11）社群系統全面升級重構工程

- `projects/SOC-VNext/PLAN.md`：完整十七節、SOC-N01–SOC-N72、原 SC01–SC256 關聯、12 批（末批兩步）、8 業務模組、12 類頁面、FB／X 雙版型及圖形示意文字化、15 項參考元件、7 項動效、10 頭像場景、限時動態、通知／私訊、推薦公式、8 CMS 入口、25 整併候選、3+10 效能目標、19 條原驗收及全部補充指示。
- `projects/SOC-VNext/tasks.json`：72 項機器可讀任務、原批次、初始依賴、逐項驗收與狀態／證據欄位。
- `projects/SOC-VNext/ACCEPTANCE.md`：19 條原驗收、72 項逐項索引及全部散列閘門。
- `projects/SOC-VNext/STATUS.md`：實際進度、SC01–SC256 歷史原文及證據待核對、限制及交接。
- `projects/SOC-VNext/references/`、`projects/SOC-VNext/references.json`：共用九站與 NAD 原文 Git blob；本輪 Library 五站版本差異說明及共用索引定位。

先 SOC-N01–06，相對優先11為登錄建議；保留256項舊工號、原72項與全部規格。統一FB／X資料與共用服務，限時動態、通知、私訊、資格、推薦與文化隱私全量治理；未授權FB抓取不恢復，受控加密及E2EE歷史衝突須查驗，不降級。Android實測、iOS與FCM按原規劃分列。登錄不等同施工、正式發布或新排程授權。

## NPM V1.0｜（12）通知與私人訊息全面升級工程

- `projects/NPM-V1.0/PLAN.md`：完整十八節、NPM01–NPM72、八類／八批、14類升級範圍、12項視覺規則、通知與私訊及動效示意文字化、12類事件、12類訊息呈現、狀態機、隱私設定、14邏輯實體、6效能目標與12最佳化項、8 CMS入口、24共用元件及14底層整併候選、13項去AI感及10組文案、18跨系統整合、17類原驗收及2個特別情境、所有分散技術規格。
- `projects/NPM-V1.0/tasks.json`：72項機器可讀任務、原八批（B01/B07共享NPM68/69不同子階段）、初始依賴、逐項驗收與狀態／證據欄位。
- `projects/NPM-V1.0/ACCEPTANCE.md`：17類原驗收、兩個特別情境、全部散列閘門、72項逐項映射。
- `projects/NPM-V1.0/STATUS.md`：真實進度、歷史待核對、限制及交接。
- `projects/NPM-V1.0/references/`、`projects/NPM-V1.0/references.json`：兩份本輪原附件完整原始 Git blob，SHA-256/bytes與本對話上傳檔核對，共用九站索引僅定位。

先 B01 NPM68盤點部分、NPM69遷移規劃，B07收尾；相對優先12為登錄建議。通知與私訊獨立業務、統一事件/連線/計數/推播、真正送達與已讀、聚合與隱私、離線冪等及共用服務完整保留；不降級既有安全、普通CMS不得任意閱私訊。Android真實驗收，iOS與FCM依原規劃分列。登錄不等同施工、發布或新排程授權。


## CII V2｜（13）內容與資訊整合全面升級工程

- `projects/CII-V2/PLAN.md`：完整17節、CII-R2-01～80、10大類、8階段、20類頁面、7來源關聯矩陣、9類CMS入口、8欄位關聯編輯、5項推薦權重及比例公式、7類動效時長、效能目標、20類整併候選、15類跨工程責任及26條原驗收；原示意文字化及全部散列規格。
- `projects/CII-V2/tasks.json`：80項機器可讀任務、8階段初始映射、依賴、驗收與證據欄位。
- `projects/CII-V2/ACCEPTANCE.md`：26條原驗收、全部散列閘門與80項逐項驗收補充。
- `projects/CII-V2/STATUS.md`：真實待施工進度、限制、補充指示與交接。
- `projects/CII-V2/references/`、`projects/CII-V2/references.json`：兩份完整原附件（本次上傳雜湊已核對一致）、共用九站索引定位。

先 CII-R2-01，協同65、73，依原8階段及真實相依協調；相對優先13為建議。內容整合層單一責任、統一搜尋／分類／關聯／收藏／推薦及CMS治理，公開索引權限隔離、來源與文化授權、推薦多樣性與隱私、全量正式複驗。與所有模組及既有工程協同，不重複施工；登錄不等同施工或正式發布授權。

## SSU V1.0｜（14）服務與支援全面升級重構工程

- `projects/SSU-V1.0/PLAN.md`：完整十六節、SSU01–SSU130、13類／13批、11類頁面、九站適用映射、視覺及互動/架構示意文字化、六類案件表單與四方言、11種案件狀態、16種動效、22類整併候選、6類CMS入口與8種權限責任、22邏輯實體、13 API分組、6服務狀態、12種統計、15安全要求、3+15效能目標及38條原驗收。
- `projects/SSU-V1.0/tasks.json`：130項原規格、原批次、初始相依、逐項驗收與進度/證據欄位。
- `projects/SSU-V1.0/ACCEPTANCE.md`：原38條、全部散列閘門及130項逐項驗收映射。
- `projects/SSU-V1.0/STATUS.md`：真實0%進度、歷史工號與證據待核對、限制及交接。
- `projects/SSU-V1.0/references/`、`projects/SSU-V1.0/references.json`：兩份本輪完整原始附件，位元組、SHA-256/Git blob核對一致；共用九站索引僅定位。

先 SSU01，原13批保留，必要基礎與資安、效能、無障礙、資料遷移從前期施工；相對優先14為建議、原P1重大安全P0。完整自助、案件、文化/權利、政策、狀態、異常、CMS、人工審核及真正監控；案件與私訊權限分離但共用基礎；沿用SSO、SMTP多供應商、通知及物件儲存，不新增幕前AI或未核准付費服務。Android真實驗收，iOS暫緩分列。登錄不等同施工、發布或新排程授權。

## ADM V9｜（15）全後台 CMS 新一輪全面升級重構工程

- `projects/ADM-V9/PLAN.md`：原14節、ADM9-001～ADM9-120、15工程類、19管理分類、10視覺規格、8動效時長、11列表規格、12圖表用途、15狀態、28整併方向、14去AI感對照、九站適用策略、4+14效能目標、7施工階段、原26條驗收、全部散列規格與示意文字化。
- `projects/ADM-V9/tasks.json`：120項機器可讀任務、7批、建議相依、驗收與證據欄位。
- `projects/ADM-V9/ACCEPTANCE.md`：原26條、散列閘門及120項逐項驗收映射。
- `projects/ADM-V9/STATUS.md`：真實進度、舊工程待核對、補充指示及交接。
- `projects/ADM-V9/references/`、`projects/ADM-V9/references.json`：兩份本輪原附件完整blob、雜湊核對、共用九站索引定位。

先ADM9-001，並從首階段核對基線、安全、元件盤點、無障礙及備份設計；相對優先15為建議。保留既有ADM、PDS、RIF、SSO及各前台業務模組原規格，不重複施工。所有設定真實連動、共用後台工作台/列表/媒體庫、內容關聯、外部服務分類、權限/安全/維運全量治理；禁止MVP、展示或部分通過即完工。登錄不等同施工、正式發布或新排程授權。


## ESI V1｜（16）外部服務整合全面升級工程

- `projects/ESI-V1/PLAN.md`：原九節、ESI01–ESI80、9類／7批、8核心目標、11管理入口、13服務分類、架構／調度／供應商列表／額度／狀態示意文字化、12 Cloudflare 資源策略、15整併候選、6+10原指標及全部散列技術規格。
- `projects/ESI-V1/tasks.json`：80項機器可讀任務、原七批、初始依賴及逐項驗收/證據欄位。
- `projects/ESI-V1/ACCEPTANCE.md`：原16指標、散列閘門、80項逐項驗收映射。
- `projects/ESI-V1/STATUS.md`：真實進度、舊工程/供應商及帳戶待查驗、補充限制與交接。
- `projects/ESI-V1/references.json`：既有 DSU/NAD 共用規範與定位索引、官方文件待核查入口；本對話無新附件。

先 ESI01–08，原七批及 P0/P1 保留，相對優先16為建議；依實際相依協同。免費優先、付費預設關閉、幕後AI、SMTP多供應商、單一閘道及安全配額治理，Cloudflare依真實帳戶免費資源，既有已授權Modal不擅停，保留PG/PostGIS/S3/VPS；不得自行切DNS或修改正式憑證、遷移或中止既有任務。登錄不等同施工、正式部署或新排程授權。

## INF V2｜（17）基礎設施全面升級重構工程

- `projects/INF-V2/PLAN.md`：原22節、INF-R01–INF-R120、12類／9批、5主機過渡分工、7重建限制、4資源預算、6組RPO/RTO、8告警門檻、9維運導航、4指標、20組九站選型、10類圖表、11動效、10風險操作、18整併候選、6健康及7任務狀態、13效能指標、15跨工程分工、30原驗收；全部散列技術規格及圖形/互動示意文字化。
- `projects/INF-V2/tasks.json`：120項原工號、原規格、9批初始映射、相依、逐項驗收及進度/證據欄位。
- `projects/INF-V2/ACCEPTANCE.md`：原30條、散列閘門及120項原逐項驗收映射。
- `projects/INF-V2/STATUS.md`：0%真實施工狀態、舊INF01–15待核對、W1/Z1重置前安全關卡、限制及交接。
- `projects/INF-V2/references.json`：兩份本輪上傳原檔 SHA-256、Git blob SHA 與 bytes 核對一致，重用 ADM-V9 的完整原始附件；DSU 九站索引僅定位。

先 B01 INF-R01–11，協同61–68重置前必要備份／獨立還原證據，101/107基線與整併盤點、113/114隔離及部署鎖前置；依原九批及真實相依施工。相對優先17與逐號相依為登錄建議，底層阻塞工作可先行。舊 INF01–15 維持暫停，W1/Z1 重置需確認備份、實際還原及明確授權；L1/S3/Android不得重置，正式切換及退役有獨立關卡；不得自行切DNS。免費優先，保留文化原始資料與必要備援，統一維運、監控、備份、安全、容器及CI/CD；不重複施工。登錄不等同實作、發布或新排程授權。

## APP V1.0｜（18）原生 App 全面升級重構工程

- `projects/APP-V1.0/PLAN.md`：原15節、APP01–APP120、12階段／8批、10目標、五分頁、全部技術規格及圖形／互動示意文字化、18動效、22共用元件、12整併候選、17狀態、10 CMS入口、12離線同步、4+13效能目標、7基礎設施、18跨工程責任及22原驗收。
- `projects/APP-V1.0/tasks.json`：120項原工號、原規格、八批、初始相依、逐項驗收及平台證據欄位。
- `projects/APP-V1.0/ACCEPTANCE.md`：22條原驗收、全部散列閘門及120項逐項驗收映射。
- `projects/APP-V1.0/STATUS.md`：真實0%施工狀態、歷史待核對、Android/iOS獨立狀態、限制及交接。
- `projects/APP-V1.0/references/`、`projects/APP-V1.0/references.json`：本輪兩份原附件完整原始 Git blob、SHA-256/Git blob SHA/bytes一致；DSU九站索引僅定位。

先APP01、APP10、APP02，依八批及真實相依施工，安全／效能／測試自首批開始；相對優先18及依賴為建議。原生介面、裝置能力及驗收由APP負責，後端及CMS等沿用1–17工程單一責任。保留四方言、逐句下方UI動效、無新增字幕、SSO、授權素材、FB/X同資料、推播與私訊、離線及同步、幕後AI。Android指定模擬器VPS與必要真機；iOS既定缺環境分列未驗證，不冒稱完成。登錄不等同施工、正式發布或新排程授權。


## LSI V1.0｜（19）舊系統盤點與功能繼承全面升級工程

- `projects/LSI-V1.0/PLAN.md`：完整原十四節、LSI01–LSI80、8類／8階段、9種處置、19模組、10特殊限制、11管理頁、9圖鑑、NAD、33整併候選、9步退役、11資產類、8重置閘門、16原指標、16繼承欄位、17原驗收及原圖形互動示意文字化。
- `projects/LSI-V1.0/tasks.json`：80項原規格、8批、建議相依、逐項驗收與證據欄位。
- `projects/LSI-V1.0/ACCEPTANCE.md`、`projects/LSI-V1.0/acceptance.json`：17原驗收、8重置閘門、16指標、80逐項驗收及散列閘門。
- `projects/LSI-V1.0/STATUS.md`：真實待盤點進度、限制、交接與匯出決策。
- `projects/LSI-V1.0/references/`、`projects/LSI-V1.0/references.json`：兩份本輪完整原附件，原 blob 核對一致、共用九站索引定位。
- 同目錄另含盤點、繼承矩陣、元件註冊、相依圖、資料映射、遷移、退役、設計映射及回滾入口；空清冊不是實際完成。

登錄序號19不代表第19順位施工。LSI01–10、21與重置前8閘門為P0前置，與INF-V2現行備份協同；其餘原八階段依真實相依。保留全部歷史原工號、已核准需求、取消決策、功能及資料；標準實作優先沿用，不重複施工、不先刪再遷移。登錄不授權施工、重置、DNS修改、正式發布或新排程。


## NSR V1.0｜（20）新一代系統架構重建工程

- `projects/NSR-V1.0/PLAN.md`：完整原十五節、NSR01–NSR96、12類／10階段、12目標、20技術選型、邏輯架構、6動效、5推薦權重、監控示意、14狀態、九站與18組優先選型、30整併候選、19跨工程分工、主機分配、目錄樹、13資產類、13效能指標、16管理欄位、25原驗收及全部原補充技術規格。
- `projects/NSR-V1.0/tasks.json`：96項原工號、原執行規格、主要階段、初始依賴、逐項驗收及證據欄位。
- `projects/NSR-V1.0/ACCEPTANCE.md`、`projects/NSR-V1.0/acceptance.json`：25原驗收、13原目標、散列強制閘門、96逐項映射。
- `projects/NSR-V1.0/specifications.json`：動效、推薦權重、狀態、整併、九站對照、19關聯、資產、管理欄位、階段與指標機器可讀副本。
- `projects/NSR-V1.0/STATUS.md`、`projects/NSR-V1.0/references.json`、`projects/NSR-V1.0/references/`：真實進度、交接、兩份完整原附件及雜湊；DSU共用索引僅定位。

NSR 是 P0 架構基礎，登錄序號20不是施工第20順位；先現有備份獨立還原與重置閘門，協同INF-V2及LSI-V1.0、NSR01–08及資料/整併盤點，依原0–9階段與真實相依，保留前19項原規格與單一責任。模組化核心、Worker、Gateway為建議，先查舊程式與實際資源。原圖形與互動示意文字化，全部數字為規劃目標非實測。登錄不等同施工、重置、切DNS、正式發布、退役或新增排程授權。


## DBM V1.0｜（21）資料庫重構與資料遷移（P0 前置）
- `projects/DBM-V1.0/PLAN.md`：原十五節、DBM01–DBM72、9類／7批、12核心目標、21邏輯Schema、8關聯節點、4摘要/5資料領域、12 CMS頁、10視覺、10動效、12遷移步驟、18類資料、15整併候選、14技術項、6效能目標、9備份規格、14原驗收及完整示意文字化。
- `projects/DBM-V1.0/tasks.json`：72項原工號及原規格、初始相依、進度、逐項驗收及證據。
- `projects/DBM-V1.0/ACCEPTANCE.md`、`projects/DBM-V1.0/acceptance.json`：14原驗收、6效能、9備份及原散列規格、資料對帳與逐項驗收。
- `projects/DBM-V1.0/STATUS.md`、`projects/DBM-V1.0/execution-state.json`：實作與正式複驗0/72、限制及接續。
- 同目錄 requirements/dependencies/performance-budget/references JSON、遷移/品質/安全/備份/切換/回滾政策及資料字典/Schema/映射/報告/證據入口。
先DBM01–08，協同LSI/INF及現行備份，安全與效能前置，P0不等於第21順位。第20項 NSR-V1.0 已登錄、架構契約待核對；無新增附件，共用設計依DSU/SCF/ADM。保全原始資料、增量同步、S=M+D+E+Q、Q歸零、全量驗收、資料回滾、保留期及正式複驗。登錄不授權施工、重置、正式部署、切DNS或新增排程。

## BAPI V1.0｜（22）後端服務與 API 架構全面升級方案（P0 基礎）

- `projects/BAPI-V1.0/PLAN.md`：原十一節、BAPI01–96、8類／8批、24服務、17管理頁、23路徑、9繼承、6協議、8權限、5快取層、6效能、27九站對照、10動效、6示意狀態、11監控、26整併候選、16請求最佳化、14跨工程責任、12總控欄位、35原驗收、全部圖形及互動示意文字化。
- `projects/BAPI-V1.0/tasks.json`：96原工號、原執行規格、逐項驗收、依賴及進度。
- `projects/BAPI-V1.0/ACCEPTANCE.md`、`projects/BAPI-V1.0/acceptance.json`：35原驗收、6效能、全部散列閘門與96逐項驗收。
- `projects/BAPI-V1.0/STATUS.md`、`projects/BAPI-V1.0/execution-state.json`：0/96實作及正式驗收、限制、交接及真實狀態。
- `projects/BAPI-V1.0/specifications.json`、`projects/BAPI-V1.0/dependencies.json`：完整表格規格、角色、路徑、動效、狀態、整併、責任及相依的機器可讀映射。
- `projects/BAPI-V1.0/references.json`、`projects/BAPI-V1.0/references/`：兩份原附件完整 blob 核對一致；共用九站索引定位。

第22項為登錄序號，P0 基礎後端前置，非第22順位；BAPI01–02依第19 LSI，BAPI03–12依第20 NSR與第21 DBM 實際架構/資料契約，非等整體工程全部正式完成才可開工。與INF及既有備份協同；安全、監控、效能基線及測試從首批開始。逐號 depends_on、P0/P1 為匯出建議，不得取代真實依賴。BAPI92 可先盤點及完成低風險安全清理、遷移準備，實際舊API/服務退役必須相容遷移、引用查驗、正式複驗、獨立核准及回滾能力；BAPI95 後先執行 BAPI96 的 PRODUCTION_REVERIFIED 子里程碑，僅證據不標 PASS，BAPI92 退役後 BAPI96 最終全量複驗與驗收，避免循環。 不重複施工，不新增正式部署、主機重置、退役或排程授權。


## SDG V1.1｜（23）全站資安與資料治理全面升級工程

- `projects/SDG-V1.1/PLAN.md`：有效完整18節、11類88有效工號、8批、24有效原驗收、完整散列規格與視覺流程文字化。
- `projects/SDG-V1.1/history/PLAN-V1.0.md`：原V1.0全18節、96工號、12類、25原驗收及原專屬文化欄位完整歷史；非執行入口。
- `projects/SDG-V1.1/REVISION.md`、`projects/SDG-V1.1/USER-INSTRUCTIONS.md`：使用者修訂及原始指示，SDG41–SDG48取消，不重編、不施工、不驗收；不刪除既有內容授權。
- `projects/SDG-V1.1/tasks.json`、`projects/SDG-V1.1/cancelled-tasks.json`：96原工號記錄，僅88有效可執行，8取消隔離，原編號不變。
- `projects/SDG-V1.1/ACCEPTANCE.md`、`projects/SDG-V1.1/acceptance.json`：原25條保留，24有效／1取消及逐項驗收、散列閘門與9指標。
- `projects/SDG-V1.1/STATUS.md`、`projects/SDG-V1.1/execution-state.json`：真實0/88、0/24，阻塞及接續；`projects/SDG-V1.1/dependencies.json`、`projects/SDG-V1.1/specifications.json`、`projects/SDG-V1.1/artifact-map.json` 完整規格、相依與目錄映射。
- `projects/SDG-V1.1/references/`、`projects/SDG-V1.1/references.json`：兩份原始附件及雜湊，九站共用索引。

第23項是登錄序號，資安與資料治理P0必要前置需與LSI/NSR/DBM/BAPI/INF/IAM從基線起協同，不是等前22項全部完工才執行。逐號依賴、P0/P1分配及驗收ID為匯出時初始索引建議；依真實契約和原批次調整並留證據。SDG41–48 CANCELLED，不得施工、排程、重新編號、驗收或計入分母；原V1.0僅歷史。安全測試、供應鏈檢查、掃描基線、效能及備份自第一批開始；不重複現有備份或OIDC輪替，不自行重置、切DNS、修改正式環境。


## AQM V1.0｜（24）自動化測試與品質管理全面升級

- `projects/AQM-V1.0/PLAN.md`：完整16節、AQM01–AQM80、10類7階段、全部散列規格與圖形互動示意文字化。
- `projects/AQM-V1.0/tasks.json`：80個逐號任務，初始相依、驗收與證據欄位。
- `projects/AQM-V1.0/ACCEPTANCE.md`、`acceptance.json`、`acceptance-matrix.json`、`quality-gates.yaml`：15原驗收、全量矩陣及6+14品質門檻。
- `projects/AQM-V1.0/STATUS.md`、`execution-state.json`、`specifications.json`、`dependencies.json`、`test-cases.json`、`traceability.json`、`artifact-map.json`：真實初始狀態、接續及機器索引。
- `projects/AQM-V1.0/references/`、`references.json`：兩份完整原附件、雜湊及共用九站索引定位。

先AQM01–08，與新基建同步前置CI/CD、缺失治理及必要基線；第24項為登錄序號非施工順位。單一總控、共用測試框架、全量正式驗收；Android實測，iOS暫緩獨立列示。登錄不新增施工、發布或排程授權。

## CICD V1.0｜（25）CI/CD 與開發部署管理全面重構

- `projects/CICD-V1.0/PLAN.md`：原十三節、CICD01–CICD80、10類／6批、12重構方向、8架構節點、控制台及部署進度示意、20 CMS頁、12 Pipeline階段、6主機／Runner分配、15整併候選、14指標、10原驗收、原預定目錄及全部散列技術規格。
- `projects/CICD-V1.0/tasks.json`：80工號、原規格、六批、初始相依、逐項驗收與進度／證據欄位。
- `projects/CICD-V1.0/ACCEPTANCE.md`、`projects/CICD-V1.0/acceptance.json`：10原驗收、14指標、80逐項驗收及全部散列閘門。
- `projects/CICD-V1.0/STATUS.md`、`projects/CICD-V1.0/execution-state.json`：真實0/80、限制與交接。
- `projects/CICD-V1.0/specifications.json`、`projects/CICD-V1.0/requirements.json`、`projects/CICD-V1.0/dependencies.json`、`projects/CICD-V1.0/artifact-map.json`、`projects/CICD-V1.0/USER-INSTRUCTIONS.md`、`projects/CICD-V1.0/references.json`：機器可讀規格、原指示、原目錄映射及共用規範定位；本對話無新附件。

第25項為登錄序號，並非固定第25順位。P0 CI/CD與工程總控前置是匯出時建議；先 CICD17、25 等清冊、完整規格讀取及跨工程契約核對，依六批與實際依賴施工。權限、隔離、備份、部署鎖、正式驗收和回滾必須從首次真實發布前具備，不能等第六批才有安全控制。具體逐號依賴與逐項測試證據為匯出補充索引，不縮減原規格。CICD78 可先盤點，實際退役前須新機制正式複驗、引用與回滾核對及必要核准；CICD80 先產生退役前正式複驗子里程碑，不記 PASS，退役後再全量複驗。iOS 缺環境 NOT_VERIFIED，不冒稱全量通過；條件式部署策略依實際能力判定並記錄。 不啟動新排程或正式發布；禁止擅切 DNS、重置主機、干擾現行 L1/S3/Android 及既有備份工作。


## SEO V1.0｜（26）SEO 與網站對外資訊曝光全面升級工程

- `projects/SEO-V1.0/PLAN.md`：完整原19節、SEO01–SEO120、12類／7批、8方向、11組Schema、8渠道、13效能指標、8編號整併及10類歸屬、21索引政策、10服務、9資料表、7發布步驟、17跨工程責任、原19驗收、架構／分享／CMS／核對表及進度示意文字化，全部散列規格保留。
- `projects/SEO-V1.0/tasks.json`：120項逐項原規格、初始相依、原七批、逐項驗收與證據欄位。
- `projects/SEO-V1.0/ACCEPTANCE.md`、`projects/SEO-V1.0/acceptance.json`：原19驗收、13指標、120逐項映射及全部散列閘門。
- `projects/SEO-V1.0/STATUS.md`、`projects/SEO-V1.0/execution-state.json`：真實進度0%、限制及接續。
- `projects/SEO-V1.0/requirements.json`、`projects/SEO-V1.0/specifications.json`、`projects/SEO-V1.0/dependencies.json`、`projects/SEO-V1.0/USER-INSTRUCTIONS.md`、`projects/SEO-V1.0/references.json`、`projects/SEO-V1.0/artifact-map.json`：原使用者指示、完整技術資料、跨工程契約、歷史引用與檔案契約；本對話無新附件。

先 SEO113 保存舊站 SEO 資料，協同 SEO01/04/08 核對核心、公開權限及基線，依原七批與真實相依施工；相對優先26為登錄建議。統一 Metadata、Sitemap、Canonical、轉址、JSON-LD、多語／四方言、分享、RSS、搜尋與 AI 曝光、CMS 與監控；不另建共用功能、不保證收錄與排名、不恢復未授權 Facebook 抓取、AI 僅幕後。登錄不等同施工、正式部署或新排程授權。

## OBS V1.0｜（27）全站可觀測性與營運維護全面升級工程

- `projects/OBS-V1.0/PLAN.md`：完整原19節、OBS01–OBS160、14類／14階段、6方向、12跨工程責任、12技術選型、4摘要及12服務健康矩陣、7資源門檻、4事故分級、6事故步驟、10操作權限、4 RPO/RTO、7公開服務、11 SLO、30日錯誤預算、11採集保存、12整併對象、16 CMS導航及10原結案；所有散列技術規格及圖形互動示意文字化。
- `projects/OBS-V1.0/tasks.json`：160項原工號、14階段、原規格、初始依賴、逐項驗收及進度／證據欄位。
- `projects/OBS-V1.0/ACCEPTANCE.md`、`projects/OBS-V1.0/acceptance.json`：10原結案、12原驗收工號、11 SLO、16散列閘門及160逐項驗收映射。
- `projects/OBS-V1.0/STATUS.md`、`projects/OBS-V1.0/execution-state.json`：真實0/160實作與正式複驗、限制及接續。
- `projects/OBS-V1.0/specifications.json`、`projects/OBS-V1.0/requirements.json`、`projects/OBS-V1.0/dependencies.json`、`projects/OBS-V1.0/USER-INSTRUCTIONS.md`、`projects/OBS-V1.0/references.json`、`projects/OBS-V1.0/artifact-map.json`：完整規格、原使用者指示、跨工程契約、引用待核對與檔案契約；無本對話新附件。

先 OBS01–08，核對既有服務／監控／VPS配置、正式基線及安全備份，與LSI/INF/NSR/BAPI/DBM/SDG/CICD協同，OBS132/133/127等安全去敏、採集器保護、資源背壓及效能自首批；原14階段及真實相依保留。第27項是登錄序號，P0基礎/P1擴充及逐項初始依賴屬建議。統一OpenTelemetry、Metrics/Logs/Traces、RUM/合成測試、CMS原生營運中心、告警事故、有限Runbook、備份實還原、獨立公開狀態、SLO及資源成本治理。避免重複建置，付費探測受控、去敏、監控故障不阻塞主站、不得任意Shell。所有建議門檻與技術選型須依實際基線和故障域核定；跨工程差異保留並核准，不擅自覆寫。整併需盤點、等效遷移、回滾及正式複驗才退役；Android真實驗收，iOS缺環境獨立NOT_VERIFIED。登錄不新增施工、正式部署、重置、切DNS、退役或排程授權。

## FINT V1.0｜（28）全站最終整合與正式環境驗收

- `projects/FINT-V1.0/PLAN.md`：完整14節、FINT01–FINT120、12類、9批、30條原驗收、24整併對象、15跨模組端對端情境、16指標、5觀察節點、8發布閘門、全部散列技術規格及圖形互動示意文字化。
- `projects/FINT-V1.0/tasks.json`、`projects/FINT-V1.0/ACCEPTANCE.md`、`projects/FINT-V1.0/acceptance.json`：逐項工號、原總體驗收、逐項映射、全部附加條件及初始狀態。
- `projects/FINT-V1.0/requirements-matrix.json`、`projects/FINT-V1.0/dependencies.json`、`projects/FINT-V1.0/release-gates.json`：前27工程原始入口、初始協作相依與八閘門；索引不代表已建立逐條追蹤或通過驗收。
- `projects/FINT-V1.0/STATUS.md`、`projects/FINT-V1.0/execution-state.json`、`projects/FINT-V1.0/USER-INSTRUCTIONS.md`、`projects/FINT-V1.0/requirements.json`、`projects/FINT-V1.0/specifications.json`、`projects/FINT-V1.0/references.json`、`projects/FINT-V1.0/artifact-map.json`：實際狀態、使用者原指示、完整技術資料與讀取契約。
- `projects/FINT-V1.0/evidence/`、`projects/FINT-V1.0/defects/`、`projects/FINT-V1.0/releases/`、`projects/FINT-V1.0/rollbacks/`、`projects/FINT-V1.0/reports/`：後續去敏紀錄目錄，目前無真實施工證據。

第28項為最終結案工程；FINT01–10 與基線、契約、品質前置。登錄快照 28 大工程、2,588 有效工項、859 條登錄驗收，另含全部散列附加規格；SDG41–48 取消不復工。FINT 不重複實作，原責任工程修復、FINT 複驗。全量正式環境驗收方可結案；iOS 暫緩建置/實機分列。登錄不等於施工、正式發布、重置、退役、切 DNS 或排程授權。


## 10. 第29大工程｜PAI V1.0 卑南族 AI 語言智慧引擎

依使用者「納入」，新增 PAI01–PAI96、32項工程驗收，原28工程不縮減。最新登錄合計 29 工程、2684 有效工項、891 工程驗收（另8取消工項及原附加閘門保留）。讀取 projects/PAI-V1.0/PLAN.md、tasks.json、ACCEPTANCE.md、acceptance.json、STATUS.md、models.json、dependencies.json 及 execution-state.json。FINT 必須讀取 projects/FINT-V1.0/extensions/PAI-V1.0.md。先四方言、模型權限/授權、資料及資源基線，再依G01/G03/G04/G06/G07真實契約協同；不等前28工程全部完工。MT雙向、TTS、STT四方言共16能力驗收＋16共用閘門；MT V3已透過Hugging Face模型庫直接核實模型卡、權重檔清單、四方言雙向支援及官方翻譯程式；V3優先、V2備選。三類模型標記已核實，不等於實際推論或正式品質已驗。Z1輕量共用Gateway、W1隔離CPU推論、S3資產、Android驗收與備份、Modal按需GPU且付費必須核實授權及預算，不增加第五台VPS。幕後AI，不新增聊天機器人；保留已取消字幕及既有資料/權限規範。每輪回報分方言實測、版本、資源、費用、阻塞與估時。全部適用必要正式複驗前不可全站結案。此次僅登錄不啟動施工/部署/重置/付費/排程。

## 第30大工程｜OAPI V1.0 OpenAPI 開放介面與開發者平台

本次完整匯入原十三節、OAPI01–96、16類／6原批、24候選公開路由、5開放等級、5配額等級、12開發者頁、6 CMS入口、4 SDK、13原驗收及全部散列技術規格，原圖與互動示意文字化。第29項已為PAI，本項改第30，原工號不改。最新登錄快照30工程、2,780有效工項、904原驗收；8取消項及全部附加閘門保留。
- `projects/OAPI-V1.0/PLAN.md`：完整規劃。
- `projects/OAPI-V1.0/tasks.json`：96逐項任務、初始相依及驗收證據欄位。
- `projects/OAPI-V1.0/ACCEPTANCE.md`、`projects/OAPI-V1.0/acceptance.json`：13原驗收、96項映射及全部散列閘門。
- `projects/OAPI-V1.0/STATUS.md`、`projects/OAPI-V1.0/execution-state.json`：真實0/96實作與正式複驗、0/13驗收。
- `projects/OAPI-V1.0/specifications.json`、`projects/OAPI-V1.0/dependencies.json`、`projects/OAPI-V1.0/references.json`、`projects/OAPI-V1.0/USER-INSTRUCTIONS.md`：機器可讀規格、初始契約相依、引用及原指示。
- `projects/FINT-V1.0/extensions/OAPI-V1.0.md`：最終全量複驗增補。

先 OAPI01/06 盤點，NSR25–32、BAPI01–96特別是BAPI04/15/23/24/54共享能力由原責任工程實作，OAPI專注對外開放及開發者中心，不重造Gateway、資料庫、認證或監控。依OAPI原G1–G6及真實任務DAG協同UEO G01/G02/G03/G04/G06/G07（G00只核對規格/閘門），安全、欄位白名單、限流、測試、監控前置。OAS 3.2.1目標、3.1.2經驗證備選；實際工具鏈待驗。免費為主，不建付費機制；MT/TTS/STT及外部AI Gateway幕後不公開；依原授權限制，不恢復SDG41–48。REBUILD V2優先：Z1正式、W1開發、S3物件、Android/備份，DB/Redis/Worker實體位置待實證，原W1公開提案保留歷史；L1升級模式禁止公開API/文件/下載/快取繞過。OAPI89先盤點、等效遷移及回滾核對，實際退役需核准與替代正式初步複驗，OAPI96最終退役後全量複驗；不造成發布循環。Android真實驗收，Swift SDK原要求保留、缺iOS環境獨立未驗。完整正式產品、13原驗收及散列閘門全部適用正式通過才能結案。示意、配額、效能值皆非實測，須依實際基線核定。當前暫停排程及G00未解閘門不變；本次不新增實作、部署、重置、退役、DNS、付費或排程授權。
