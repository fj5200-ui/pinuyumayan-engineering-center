# （30）OAPI V1.0｜OpenAPI 開放介面與開發者平台建設規劃
原對話規劃第29項；GitHub 第29項已為 PAI-V1.0，本次匯入改登錄第30，全部 OAPI01–96 工號不變。日期 2026-12-02；適用卑南族文化綜合平台。登錄不是施工或部署授權。

## 一、核心建設目標
第22項 BAPI 負責內部服務/API 架構，第30項負責 API 標準化、對外開放、開發者平台、授權與營運。不是單建 Swagger 文件，而是正式供外部網站、研究機構、第三方應用與原生 App 串接的 API 生態系統。九目標：
- 全站 API 規格統一及自動文件化。
- 建立卑南族文化開放資料服務、獨立開發者中心。
- 整合網站、CMS、Android、iOS API 契約。
- API Key 申請、權限、配額及用量管理。
- SDK、串接範例、互動式 API 測試。
- API 監控、快取、限流及異常防護。
- 統一自動化工程總控與 CI/CD。
- 完整正式環境交付，不採 MVP 或展示版。
截至2026-12-02官方規格索引已核對最新 OAS 3.2.1（2026-09-10），目標3.2.1，若框架、驗證/SDK工具不相容，經驗證採3.1.2；不得把官方規格存在當作實際工具鏈通過。

## 二、整體系統架構（原圖文字化）
官方網站／原生 App／研究機構／第三方應用 → Cloudflare 安全入口（WAF、DDoS、CDN）→ 統一 API Gateway（身分驗證、限流、路由、稽核）→ Public API（公開資料）、Partner API（授權應用）、Internal API（內部服務）等獨立存取面 → 共用業務服務（文化、部落、族語、影音、會員、CMS）→ PostgreSQL/PostGIS、Redis（快取/限流）、S3（媒體物件儲存）。不另建重複文化資料庫；Internal API另設私有存取邊界。原圖視覺：上四個來源、中央 Cloudflare 橙色、Gateway 藍色、三分支青色、底部三資料服務；僅架構示意，不定品牌色。

## 三、API 開放等級
| 類型 | 使用對象 | 存取方式 |
|---|---|---|
| Public API | 一般開發者、公開網站 | 匿名低配額或 API Key |
| Partner API | 研究機構、合作單位 | 審核及授權 |
| Member API | 網站及 App 會員 | 會員存取權杖 |
| Admin API | CMS 管理人員 | 統一會員認證、權限矩陣 |
| Internal API | VPS 間服務 | 私有網路、服務身分驗證 |
公開與管理 API 分路由、權限及文件，不能直接對外公開全部內部介面。

## 四、對外開放 API 項目
統一沿用 /api/v1/ 版本架構；以下24條候選路由皆前綴 /api/v1/public/，逐項核定既有路由、Scope、授權、資料欄位與相容性。
| 路徑 | 功能 |
|---|---|
| `/public/tribes` | 部落清單 |
| `/public/tribes/:id` | 部落詳細資訊 |
| `/public/culture` | 文化探索 |
| `/public/history` | 族群歷史 |
| `/public/ceremonies` | 傳統祭儀 |
| `/public/clothing` | 傳統服飾 |
| `/public/songs` | 傳統歌謠 |
| `/public/stories` | 人物及傳說故事 |
| `/public/places` | 部落景點 |
| `/public/geojson` | 地理圖資 |
| `/public/media` | 影音典藏 |
| `/public/languages` | 族語語別 |
| `/public/dictionary` | 族語詞典 |
| `/public/sentences` | 族語例句 |
| `/public/pronunciations` | 授權公開的族語音檔 |
| `/public/daily-word` | 每日族語 |
| `/public/events` | 活動消息 |
| `/public/news` | 最新消息 |
| `/public/calendar` | 文化活動日曆 |
| `/public/search` | 跨模組搜尋 |
| `/public/datasets` | 開放資料集目錄 |
| `/public/licenses` | 資料授權資訊 |
| `/public/changes` | 資料異動紀錄 |
| `/public/status` | 公開服務狀態 |
每筆文化資料依型別保留來源、授權、部落、語別、更新日期、引用方式；第三方來源未取得適當授權不得再開放。MT/TTS/STT及外部AI Gateway 仍幕後，預設不對外開放。不得藉此恢復 SDG41–48 已取消的專屬治理；沿用既有業務公開/授權規則。

## 五、開發者中心視覺設計（原示意完整文字化）
概念為深色 #111820 背景、頂部程式圖示與 PINUYUMAYAN DEVELOPERS、右側選單；DEVELOPER PLATFORM / V1；主標「讓文化資料連結更多應用」，副文「探索卑南族文化、部落、語言及影音資料，建立你的文化應用服務。」；雙按鈕「開始串接 API」「閱讀開發文件」。四格（API 文件／完整介面規格、開放資料／文化與族語資料集、API 金鑰／應用程式授權、服務狀態／API 運作資訊），book/database/key/activity圖示。概念色 #82b9b0、#226b60、#1b2631、#0b1117、#f8fafc、#94a3b8；正式沿用品牌及 DSU，非新核定色。底部 GET /api/v1/public/tribes，Response example: {"data":[...],"meta":{"page":1,"limit":20}}（僅示意非實際 JSON 回應）。
| 頁面 | 功能 |
|---|---|
| 開發者首頁 | API 介紹及快速入門 |
| API Reference | 完整介面規格 |
| API Playground | 互動式請求測試 |
| 開放資料中心 | 資料集瀏覽與下載 |
| 我的應用程式 | 第三方應用管理 |
| API Key 管理 | 建立、撤銷、輪替 |
| API 用量中心 | 即時用量與歷史統計 |
| SDK 下載 | 各語言 SDK |
| Webhook 管理 | 授權事件訂閱 |
| Changelog | API 版本異動 |
| 服務狀態 | 可用性及維護公告 |
| 開發者支援 | 問題回報與串接協助 |
全面沿用全站設計系統、深淺色、響應式、多語、無障礙、骨架屏、頁面轉場、圖表動畫及降低動態效果。避免把未整合的預設 Swagger 介面當正式首頁。

## 六、CMS API 管理中心
既有 CMS 增加「OpenAPI 與開發者管理」，不另設登入。原示意儀表板：標題 API 管理總覽、2x2 摘要 今日 API 請求24,580、有效 API Key 36、平均回應時間82ms、成功率99.98%；24h青色面積/折線圖、00:00/06:00/12:00/18:00/24:00刻度，局部更新；導航：API 端點管理、開發者與應用程式、金鑰權限與配額、開放資料審核、安全事件與請求稽核、API版本與文件發布；清單圖示與箭頭。以上值為示意，非正式監控。
管理員可設定 API 開放狀態、資料欄位、授權範圍、流量上限、快取時間、開發者審核、封鎖規則、緊急停用；不必每次修改程式碼。配置需真實連動、具稽核、權限及驗證，不能憑設定突破業務授權。

## 七、API 配額管理
免費為主，不建立付費機制，CMS可調初始值，待壓測校準：
| 等級 | 每分鐘 | 每日 |
|---|---:|---:|
| 匿名訪問 | 30 | 500 |
| 一般開發者 | 120 | 20,000 |
| 認證開發者 | 300 | 100,000 |
| 合作機構 | 1,000 | 500,000 |
| 內部服務 | 依服務設定 | 依服務設定 |
另控制併發、查詢複雜度、大量下載、媒體頻寬、高成本服務，避免僅請求數造成資源耗盡。

## 八、API 技術規格
| 項目 | 規劃 |
|---|---|
| 後端框架 | 延續 NestJS、TypeScript（實際版本待盤點） |
| API 架構 | RESTful API |
| 規格描述 | OpenAPI 3.2.1 目標；3.1.2 經驗證備選 |
| 文件格式 | JSON、YAML |
| 身分認證 | OAuth 2.0、OIDC、API Key |
| 權限控管 | RBAC、ABAC、Scope |
| 錯誤格式 | RFC 9457 Problem Details |
| 分頁 | Cursor、Offset |
| 資料格式 | JSON、CSV、GeoJSON |
| 即時服務 | SSE、WebSocket |
| 事件通知 | Webhook |
| 資料庫 | PostgreSQL、PostGIS |
| 快取與限流 | Redis |
| 媒體資料 | S3 相容物件儲存 |
| 監控 | OpenTelemetry、Prometheus、Grafana |
| SDK | TypeScript、Python、Kotlin、Swift |
NestJS 官方可生成 OpenAPI，正式環境不直接暴露全部控制器 Swagger；公開、合作、管理與內部規格分開輸出並保護文件路由。認證遵循 RFC9700，錯誤 RFC9457；OWASP API Security Top 10。工具鏈與正式服務未測。

## 九、四台 VPS 資源整合
原對話提案（歷史，保留不可直接施工）：W1 API Gateway、公開 API、開發者中心、CMS；Z1 資料庫、快取、佇列、限流、背景工作；S3 VPS 資料集下載、影音、音檔；模擬器 VPS Android API驗證、隔離式契約測試及SDK測試。Cloudflare對外安全入口、資料庫與內部服務不直接公開；L1原升級管制遵循總控。
**匯入調和（生效）**：依 MASTER-CONTROL.md §9、control/master.json infrastructure_topology 核定 REBUILD V2，Z1 為正式 Web/CMS/API/Gateway及開發者中心；W1 工程開發、CI/CD、隔離測試，不直接承接正式公開流量；DB/Redis/Worker實際物理落點依 INF/NSR/DBM/BAPI 盤點、容量、IOPS、延遲、隔離與復原核定；S3資料集下載、影音、音檔（依公開授權與原物件服務）；Android/備份 VPS Android API、SDK及隔離契約測試，維持備份與獨立還原資源。L1僅過渡，禁止OS修補/重啟，升級模式阻斷所有公開API，保留授權管理入口；未核准不切DNS/退役/重置。四台最大化不添購第五台。

## 十、完整工程清單 OAPI V1.0
96項、16類、各6項；規劃完成，尚未施工，原工號不改。以下逐項標題保持原文，第三欄是匯入時將原散列要求映射及必要安全補充，非另編工號。
- OAPI01–OAPI06：API 盤點與架構整合
- OAPI07–OAPI12：OpenAPI 契約與文件
- OAPI13–OAPI18：文化與部落資料
- OAPI19–OAPI24：族語與影音資料
- OAPI25–OAPI30：開放資料集管理
- OAPI31–OAPI36：開發者中心視覺與版型
- OAPI37–OAPI42：動態效果與互動體驗
- OAPI43–OAPI48：開發者帳號與應用管理
- OAPI49–OAPI54：API Key 與權限
- OAPI55–OAPI60：配額、限流與安全防護
- OAPI61–OAPI66：CMS API 管理中心
- OAPI67–OAPI72：SDK 與 API Playground
- OAPI73–OAPI78：Webhook 與資料異動
- OAPI79–OAPI84：效能、快取與監控
- OAPI85–OAPI90：共用服務整合及重複元件清理
- OAPI91–OAPI96：自動化測試、正式發布及驗收
| 工號 | 原任務 | 執行與驗收映射 |
|---|---|---|
| OAPI01 | 既有 API 全量盤點 | 核對既有路由、使用端、正式版本、公開狀態與責任，建立清冊 |
| OAPI02 | API 開放等級分類 | 建立 Public/Partner/Member/Admin/Internal 邊界與存取方式 |
| OAPI03 | 路由及命名統一 | 沿用 /api/v1/；查現有路由相容、版本及命名 |
| OAPI04 | 既有 Gateway 整合 | 重用 BAPI Gateway，不另建第二閘道；維護模式不得繞過 |
| OAPI05 | 資料服務重用 | 透過共用業務服務，禁止另造文化資料庫 |
| OAPI06 | 工程相依性核對 | 核對 NSR25–32、BAPI01–96 及相關工程，重用原工號和證據 |
| OAPI07 | 規格版本相容驗證 | OAS 3.2.1 目標；實測框架、validator、renderer、SDK generator；不相容則記錄採 3.1.2 |
| OAPI08 | 共用 Schema 定義 | 共用 JSON Schema、輸入/輸出 DTO、分頁、過濾、例示；來源授權等欄位依資料型別 |
| OAPI09 | 公開與內部契約分離 | 獨立輸出公開/合作/管理/內部契約，管理及內部文件需真正保護 |
| OAPI10 | 錯誤回應標準化 | 沿用 BAPI RFC 9457 Problem Details，不洩漏內部例外 |
| OAPI11 | 文件自動生成 | NestJS 文件生成、JSON/YAML、文件與正式實作一致 |
| OAPI12 | 契約版本與破壞性變更檢查 | 版本差異、breaking-change CI gate、舊介面相容遷移 |
| OAPI13 | 部落資料 API | tribes 清單與詳細、只公開核准部落及欄位 |
| OAPI14 | 歷史文化 API | culture/history 與來源、授權、部落、日期及引用 |
| OAPI15 | 祭儀資料 API | ceremonies 依原業務公開限制，未核准不公開 |
| OAPI16 | 傳統服飾 API | clothing 保留來源、語別/部落等適用欄位 |
| OAPI17 | 傳統歌謠及故事 API | songs/stories 原資料和權利，禁止未授權再散布 |
| OAPI18 | 景點及地理圖資 API | places/geojson 依 TMAP 共用地理資料及公開精度/權限 |
| OAPI19 | 四語別資料 API | languages 南王、知本、建和、西群分列，沿用原LL語別契約 |
| OAPI20 | 詞典查詢 API | dictionary 查詢/分頁，依來源授權，不混語別 |
| OAPI21 | 例句查詢 API | sentences 例句及原始語別/來源 |
| OAPI22 | 授權音檔 API | pronunciations 僅授權公開音檔，私有儲存不得洩漏 |
| OAPI23 | 每日族語 API | daily-word 接入原每日族語及語別切換 |
| OAPI24 | 影音典藏 API | media 授權影音，重用原播放器/物件服務 |
| OAPI25 | 資料集目錄 | datasets 目錄，標明資料範圍/版本 |
| OAPI26 | 授權與來源欄位 | licenses、每筆資料適用來源/授權/引用/部落/語別/更新日 |
| OAPI27 | 開放欄位白名單 | 核准欄位白名單，過濾私人及未核准資料；預設拒絕 |
| OAPI28 | JSON 與 CSV 匯出 | JSON/CSV 僅授權資料，限制下載資源 |
| OAPI29 | GeoJSON 匯出 | GeoJSON 僅公開許可座標與圖資 |
| OAPI30 | 資料集版本及下載管理 | 資料集版本、下載、changes 異動及撤銷/快取失效 |
| OAPI31 | 開發者首頁 | PINUYUMAYAN DEVELOPERS 首頁、快速入門、4入口及請求回應示意 |
| OAPI32 | API 文件版型 | API Reference 採網站設計系統，不直接用裸 Swagger |
| OAPI33 | 資料中心版型 | 資料集瀏覽/下載、授權與來源 |
| OAPI34 | 個人管理介面 | 我的應用、金鑰、用量、Webhook、SDK 等完整頁面 |
| OAPI35 | 深淺色與品牌整合 | 沿用 DSU/SCF 品牌及深淺色，概念示意非定案 |
| OAPI36 | 多語及響應式版型 | 響應式、多語、無障礙及真實操作 |
| OAPI37 | 頁面轉場 | 共用轉場及動效管理 |
| OAPI38 | 骨架屏載入 | 骨架屏代替載入文字，保留錯誤/空狀態 |
| OAPI39 | 請求與回應狀態 | Playground 真實等待/成功/錯誤/取消 |
| OAPI40 | 圖表動態效果 | 用量與監控圖表局部更新及動效 |
| OAPI41 | 操作回饋與異常狀態 | 異常回饋、開發者支援、服務狀態 |
| OAPI42 | 降低動效及無障礙 | Reduced Motion、鍵盤、焦點、對比、讀屏及響應式 |
| OAPI43 | 既有會員 SSO 整合 | 既有單一會員及 IAM，不另設登入 |
| OAPI44 | 開發者資格申請 | 匿名/一般/認證開發者分層，申請與審核 |
| OAPI45 | 應用程式建立 | 我的應用及所屬人/權限管理 |
| OAPI46 | 合作機構審核 | Partner API 需審核授權 |
| OAPI47 | 應用程式停權 | 停權撤銷存取、失效快取及稽核 |
| OAPI48 | 開發者支援整合 | 共用 SSU 案件支援、回報與串接協助 |
| OAPI49 | API Key 安全生成 | 安全隨機生成、避免 URL/log 暴露，明文僅必要一次顯示 |
| OAPI50 | 金鑰雜湊與儲存 | 不可逆驗證雜湊或等效受控設計，禁止公開 Git 存密鑰 |
| OAPI51 | Scope 權限矩陣 | RBAC/ABAC/Scope 與公開/合作/會員/管理/內部隔離 |
| OAPI52 | 金鑰輪替及撤銷 | Key rotation、revoke、停權及即時驗證 |
| OAPI53 | OAuth 授權整合 | OAuth 2.0/OIDC、RFC9700，重用 IAM |
| OAPI54 | 物件及欄位層權限驗證 | 物件/欄位層授權及 BOLA/BOPLA 負向測試 |
| OAPI55 | 匿名流量控制 | 匿名 30/min、500/day 初始值；分散式計量 |
| OAPI56 | 金鑰配額管理 | 一般120/20000、認證300/100000、合作1000/500000、內部依服務；CMS可調 |
| OAPI57 | 併發及資源上限 | 併發、查詢複雜度、下載、媒體頻寬及高成本服務限制 |
| OAPI58 | Cloudflare 安全策略 | 共用 Cloudflare WAF/DDoS/CDN；不公開資料庫 |
| OAPI59 | 異常請求偵測 | 異常偵測、封鎖、429及監控，不記秘密 |
| OAPI60 | 緊急停用及稽核 | 緊急停用、稽核；L1 升級模式公開 API 阻斷 |
| OAPI61 | API 管理儀表板 | 共用 CMS OpenAPI與開發者管理，真實請求/Key/延遲/成功率及24h圖 |
| OAPI62 | 端點開關及欄位設定 | 開放狀態、欄位白名單、快取、限制，可配置且真實連動 |
| OAPI63 | 開發者管理 | 開發者、應用及合作審核 |
| OAPI64 | 配額與授權管理 | 金鑰、Scope、配額管理及真實執行 |
| OAPI65 | 安全與用量報表 | 安全事件與請求稽核、用量歷史、限權去敏 |
| OAPI66 | 設定異動及審核紀錄 | 版本與文件發布、設定異動/審核/緊急停用 |
| OAPI67 | TypeScript SDK | TypeScript 契約生成與實際請求測試 |
| OAPI68 | Python SDK | Python 契約生成與實際請求測試 |
| OAPI69 | Kotlin SDK | Kotlin 生成、建置及 Android 串接實測 |
| OAPI70 | Swift SDK | Swift 生成、建置與契約驗證；缺環境據實 NOT_VERIFIED，保留補驗 |
| OAPI71 | 隔離式 API Playground | 隔離式測試，不暴露真實密鑰、私有路由或任意代理 |
| OAPI72 | SDK 文件及版本發布 | 四 SDK 文件、範例、版本和下載 |
| OAPI73 | 事件類型定義 | 共用事件契約、核准資料變更 events |
| OAPI74 | 訂閱及授權管理 | Webhook 訂閱/取消/Scope/授權 |
| OAPI75 | 簽章與防重放 | 簽章驗證、時間窗、防重放及輪替 |
| OAPI76 | 重試及死信管理 | 有界重試、死信、去重和觀測 |
| OAPI77 | SSRF 防護 | 阻斷私網/metadata/redirect/DNS rebinding 等 SSRF 風險 |
| OAPI78 | 資料異動紀錄 | 公開 changes、版本、合法異動紀錄及隱私過濾 |
| OAPI79 | Redis 快取 | 重用 Redis 及限流，按授權/語別/版本隔離快取 |
| OAPI80 | HTTP 快取與 ETag | HTTP Cache-Control/ETag；授權撤銷、維護模式及更新失效 |
| OAPI81 | 資料庫索引優化 | PostgreSQL/PostGIS 索引和查詢計畫 |
| OAPI82 | 請求追蹤及指標 | 共用 OTel/Prometheus/Grafana，去敏，真實監控 |
| OAPI83 | 慢請求分析 | 慢請求及錯誤分析、P95 與可用性 |
| OAPI84 | 容量與壓力測試 | 以實際負載、資料量及邊界測量快取P95≤100ms、一般≤300ms、可用性≥99.95%目標 |
| OAPI85 | 共用 API Client 整合 | 網站/CMS/Android/iOS 契約與 Client，沿用 BAPI |
| OAPI86 | 共用認證服務整合 | 統一 SSO 及權限，無獨立登入 |
| OAPI87 | 共用搜尋及媒體服務整合 | 重用 CII search、LL/AV/S3，events/news/calendar/status共用原業務 |
| OAPI88 | 共用監控服務整合 | 重用 OBS，禁止重複監控服務 |
| OAPI89 | 重複 API 及元件清理 | 盤點重複端點/元件、等效遷移、引用查驗、回滾、授權後才退役 |
| OAPI90 | 舊介面相容及遷移 | 相容舊介面與破壞性變更治理，保留必要依賴 |
| OAPI91 | 契約及回歸測試 | CI 契約/回歸、文件覆蓋率100%、契約測試100% |
| OAPI92 | 權限及資安測試 | 權限隔離100%、高風險漏洞0、OWASP API Security Top 10、Key撤銷與停權 |
| OAPI93 | 網站與 App 串接測試 | 網站/CMS/Android 全量實際串接；iOS SDK建置與契約，實機既定暫緩 |
| OAPI94 | CI/CD 及回滾演練 | 實際 CI/CD、備份/復原、部署鎖及回滾演練 |
| OAPI95 | 正式環境發布 | 核准 Z1 正式發布，L1 管制、公開 API 不繞過；不擅切DNS |
| OAPI96 | 全量驗收與總控登錄 | 原13項驗收及所有散列條件、96工號正式複驗與FINT交接，未通過不可結案 |

## 十一、自動化施工順序
OAPI 自身批次 G1–G6（不是 UEO G00–G07）：G1 架構與契約 OAPI01–12；G2 文化資料與開放資料 OAPI13–30；G3 開發者中心與介面 OAPI31–42；G4 認證、授權與管理中心 OAPI43–66；G5 SDK、事件、效能及整合 OAPI67–90；G6 正式環境全量驗收 OAPI91–96。API契約後端基礎就緒即提前建立，供前台/CMS/App同步開發，不等全站完成才補文件。NSR25–32、BAPI01–96 實際相依性核對，重複工作沿用原工號及驗收證據。批次為協作里程碑；欄位白名單、權限、安全、限流、測試及基線必須前置，不可等G4才保護G2；依逐號DAG和實際契約並行。
整併候選須盤點、等效遷移、引用/回滾核對、替代正式複驗和必要核准才退役。OAPI89 先盤點與低風險遷移；須部署後退役者以 OAPI96 初步正式複驗子里程碑支持，不算PASS，退役後再全量複驗，禁止循環。

## 十二、正式環境驗收標準（原13項）
| 項目 | 目標 |
|---|---|
| API 文件覆蓋率 | 100% 核准上架端點 |
| API 契約測試 | 100% 通過 |
| 權限隔離測試 | 100% 通過 |
| 公開 API P95 快取回應 | ≤ 100 ms |
| 一般資料查詢 P95 | ≤ 300 ms |
| API 可用性目標 | ≥ 99.95% |
| 公開資料來源與授權 | 100% 完整 |
| 金鑰撤銷與停權 | 驗證生效 |
| 高風險安全漏洞 | 0 項 |
| 網站、CMS、Android | 全量串接驗收 |
| iOS SDK | 建置與契約驗證 |
| 重複服務 | 完成整合清理 |
| 部署與回滾 | 實際演練通過 |
效能值為工程目標，在明確負載、量測邊界、測試環境、資料規模驗證；沿用其他工程更嚴格適用標準，觀測期不足不宣稱 SLO 通過。資安納入 OWASP API Security Top 10。Android真實串接，Swift SDK建置/契約原要求保留，iOS建置或實機缺環境須獨立NOT_VERIFIED，依既定例外補驗，不得假PASS。全量正式環境驗收，不部分通過。

## 十三、統一工程管理中心登錄
原第29（建議），現第30（避免 PAI 已登錄衝突）；OAPI V1.0；OAPI01–OAPI96；GitHub fj5200-ui/pinuyumayan-engineering-center；施工0/96、正式複驗0/96、13原驗收0/13，PENDING；完整正式環境發布、全量通過。此次只匯入，未測套件相容、未部署、未修改排程；維持既有總控暫停和 G00 授權閘門，原已取得授權不擴大。所有示意值不計入進度。使用者要求「規劃openapi」「將本對話所有工程規劃、工程編號、補充指示、技術規格、執行進度及驗收條件，整合匯入github」。原圖及互動收合以文字和96條機器任務保存。不得省略、不得重複施工。
