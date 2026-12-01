# BAPI V1.0｜完整驗收條件

原對話七組35項，全數未驗證。逐號驗收為匯出補充映射，不替代 PLAN.md 原規格。
原互動勾選工具有七組，每組五項，共35項；初始勾選0/35、0%，依手動勾選計算各組及總計，具複製 Markdown 驗收清單功能。此處僅為手動檢核工具，不連接正式環境，也不代表實際工程進度。

### 後端架構
- [ ] 全部原有功能完成繼承
- [ ] 領域模組責任清楚
- [ ] 無未處理的循環依賴
- [ ] 服務健康檢查及故障隔離正常
- [ ] 無重複或失效的背景服務
### API 契約
- [ ] 全部使用中 API 納入契約管理
- [ ] Web、CMS、App 回應格式相容
- [ ] 錯誤、分頁、篩選及排序正常
- [ ] 冪等性及併發衝突測試通過
- [ ] 舊 API 退役具有完整證據
### 業務功能
- [ ] 文化、部落、影音、族語 API 正常
- [ ] 四方言與音檔服務正常
- [ ] 活動、消息及 CMS 發布正常
- [ ] 社群、收藏、搜尋及推薦正常
- [ ] 通知、私人訊息及即時通訊正常
### 安全
- [ ] SSO、OIDC 與權限矩陣正常
- [ ] 資源層級及欄位層級越權測試通過
- [ ] 限流、Token 撤銷及金鑰管理正常
- [ ] 私密資料不會進入公開快取
- [ ] 無未處理的發布阻斷級安全問題
### 效能與穩定性
- [ ] 完成新舊效能基線比較
- [ ] 核心 API 延遲及錯誤率符合核准目標
- [ ] 背景任務重試、取消、續作正常
- [ ] 外部服務故障降級正常
- [ ] 壓力及長時間負載測試通過
### 管理介面
- [ ] CMS 所有服務管理頁面正常
- [ ] 監控圖表使用真實資料
- [ ] 完整載入、錯誤及權限狀態
- [ ] 深淺色、響應式及無障礙驗收
- [ ] 動效及去除 AI 感規格通過
### 正式發布
- [ ] 備份與還原演練通過
- [ ] 資料庫與 API 版本相容
- [ ] 正式部署及回滾驗證
- [ ] 正式站及 Android 實際複驗
- [ ] 所有證據已納入工程總控

iOS 因目前缺乏實際驗證環境，須分別保留 API 契約相容測試與裝置驗收待辦，不得將 Android 測試結果當作 iOS 已通過。


## 散列強制閘門
- [ ] 原十一節、BAPI01–96及全部散列規格、原35驗收、6指標、10動效、24服務、17管理頁、23路徑、26整併候選、16請求最佳化、圖形/互動文字化均保留
- [ ] 完整正式產品，不接受MVP、展示、骨架、部分通過
- [ ] 先確認舊程式、API、VPS與原功能；不擅自刪除、重置、DNS切換、干擾既有備份及OIDC輪替
- [ ] W1/Z1重置前獨立可還原備份與明確授權；L1、S3、Android/備份主機維持服務
- [ ] 既有SSO/OIDC、權限矩陣、敏感操作驗證授權一小時（非OTP有效期）；未設定SMTP依既定政策停驗證，不偽造驗證
- [ ] 保留文化與媒體授權、四方言、新語料、原始/合成音檔區分、共用播放器、取消字幕工程、既有FB授權限制、CMS配置與內容關聯
- [ ] 推薦先權限過濾，保留其他部落曝光；AI幕後免費優先付費預設停用
- [ ] 非同步任務持久化、有限重試、冪等、事件補送，正式指標與圖表真實
- [ ] 私密資料禁公開快取，撤回同步快取索引；不得在公開 repo 存秘密或私人資料
- [ ] 所有九站與NAD原文依共用索引核對適用性；不新建重複UI或服務
- [ ] 效能數字為原建議，按實際環境與NSR/DBM契約校準，不把示意當實測；Android實測，iOS既定缺環境獨立NOT_VERIFIED
- [ ] 所有正式發布前確認明確授權、可還原備份、相容性、部署鎖、演練與回滾，正式環境完整複驗；不可只用測試環境冒稱完成

## 六項原效能目標
- [ ] 一般讀取 API P95：≤ 250 ms（建議目標、未實測）
- [ ] 一般寫入 API P95：≤ 500 ms（建議目標、未實測）
- [ ] 核心 API 月可用率目標：99.9%（建議目標、未實測）
- [ ] 非預期伺服器錯誤率：≤ 0.1%（建議目標、未實測）
- [ ] 全站搜尋 API P95：≤ 500 ms（建議目標、未實測）
- [ ] 管理介面操作回饋：≤ 100 ms（建議目標、未實測）

## BAPI01–BAPI96 逐項驗收映射
- [ ] BAPI01｜現有後端盤點：清查路由、API、服務、容器、依賴、呼叫關係；路由、API、服務、容器、依賴與呼叫方清冊對照實際版本及證據；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI02｜功能繼承矩陣：對照新舊 API 與全部客戶端使用情況；全部原功能及客戶端有一對一映射，取消項及缺口明列；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI03｜領域模組重構：明確劃分業務責任與資料所有權；服務所有權、邊界與依賴圖獲核定；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI04｜統一 API Gateway：整合路由、限流、認證與追蹤入口；統一入口路由、驗證、限流、追蹤和旁路阻擋測試；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI05｜業務邏輯分層：分離 Controller、Application、Domain、Infrastructure；分層責任與禁止跨層依賴的架構測試；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI06｜資料存取層：統一 Repository 與交易管理；資料存取與交易提交／回滾測試、無重複連線治理；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI07｜依賴管理：清理重複套件、循環依賴及不必要的跨模組引用；依賴掃描、循環偵測及移除前後回歸；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI08｜共用後端核心：統一驗證、錯誤、日期、權限與資料轉換；共用驗證、錯誤、日期、權限、資料轉換跨模組一致；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI09｜設定管理：環境隔離、型別驗證、設定版本管理；環境隔離、錯誤設定拒絕及設定版本回滾；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI10｜服務生命週期：啟動、停止、健康檢查、優雅關閉；存活／就緒檢查與優雅關閉，未完成請求妥善處置；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI11｜服務依賴治理：明確服務依賴及故障影響範圍；依賴圖與故障傳播／隔離測試；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI12｜舊服務相容層：保留必要舊端點，逐步遷移並退役；使用中舊端點相容，退役前確認客戶端遷移及正式證據；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI13｜API 命名規範：統一路徑、資源名稱、HTTP Method；路徑與方法命名檢查、OIDC 標準端點保留；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI14｜API 版本控制：版本相容性、棄用公告、退役條件；版本相容、棄用通知與退役紀錄；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI15｜OpenAPI 契約：定義 Request、Response、Schema、Security；使用中 API 全量契約、Schema、安全定義與 CI 驗證；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI16｜統一回應結構：資料、分頁、必要的 Metadata；成功、分頁、Metadata 及檔案／串流／204例外測試；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI17｜統一錯誤契約：RFC 9457、錯誤分類及追蹤編號；RFC9457與追蹤編號、錯誤不洩密；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI18｜資料驗證：型別、格式、範圍、長度、業務規則；不合格型別／格式／長度／業務值遭拒；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI19｜分頁標準化：Cursor Pagination、必要的頁碼分頁；游標穩定、末頁、空資料及必要頁碼分頁；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI20｜篩選排序標準化：白名單欄位、穩定排序、複合篩選；白名單排序、複合篩選、同值穩定性；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI21｜API 冪等性：Idempotency Key、重複請求保護；重複提交不產生重複副作用；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI22｜併發控制：ETag、版本欄位、編輯衝突處理；並行寫入衝突被偵測而非靜默覆蓋；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI23｜客戶端 SDK：Web、CMS、Android、iOS 契約同步；四端 SDK 契約生成或同步與相容測試；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI24｜契約回歸測試：Breaking Change 偵測與相容性測試；CI 檢出破壞性變更，舊客戶端相容；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI25｜文化內容服務：整合內容、分類、人物、祭典與發布狀態；文化資料、分類、人物、祭典及公開狀態一致；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI26｜部落地理服務：部落、景點、座標、地理篩選及空間查詢；全公開部落、中文族語別名、視野空間查詢及授權；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI27｜影音典藏服務：作品、收錄清單、媒體授權與播放來源；作品／收錄清單／授權／媒體入口完整，不新增字幕；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI28｜族語學習服務：四方言、語料、例句、音檔及學習進度；四方言、新語料、例句、音檔來源及學習進度；S3與逐句播放契約；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI29｜活動與日曆服務：共用日期、時區、活動狀態及排程；活動時區、日期、排程狀態一致；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI30｜消息與公告服務：新聞、公告、排程發布及臨時橫幅；公告排程、發布與取消發布、橫幅到期；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI31｜會員及偏好服務：公開檔案、個人設定、偏好資料；公開檔案、私密設定及偏好權限正確；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI32｜社群服務：貼文、留言、互動、追蹤、限時動態；貼文、留言、追蹤、限時動態及到期授權正常；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI33｜收藏服務：統一各類內容的收藏與取消收藏；跨模組收藏一致、重複操作冪等；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI34｜搜尋與推薦服務：全站索引、複合搜尋、個人化排序；複合搜尋、撤回同步、偏好及推薦多樣性；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI35｜內容關聯服務：部落、人物、方言、文章、影音及活動關聯；關聯完整、雙向查詢與發布權限正確；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI36｜CMS 與支援服務：草稿、預覽、發布、回饋、檢舉及工單；草稿預覽發布回饋檢舉工單，角色權限與稽核；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI37｜統一工作佇列：集中管理非同步任務及優先順序；持久佇列、優先級與重啟不遺失任務；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI38｜Worker 工作程序：獨立執行耗時作業，限制資源與併發；併發上限、資源隔離及工作執行證據；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI39｜任務狀態機：等待、執行、成功、失敗、取消；合法狀態轉移、真實進度與終態；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI40｜重試機制：指數退避、Jitter、最大重試次數；有限退避與抖動、永久錯誤不無限重試；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI41｜死信佇列：隔離永久失敗任務，保留原因與安全重送；死信原因、授權重送與冪等；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI42｜任務中斷與續作：Checkpoint、租約、取消與恢復；租約過期、中斷續作、取消及檢查點；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI43｜排程統一：Cron、排程去重、分散式鎖；排程去重與鎖競爭，無重複副作用；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI44｜事件契約：事件名稱、版本、來源與資料格式；事件名稱、版本、來源及 payload Schema；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI45｜Transactional Outbox：避免業務資料提交成功卻遺失事件；資料提交與 outbox 原子性、重送消費去重；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI46｜即時通訊服務：WebSocket、SSE、重連、事件補送；WS重連驗權、SSE事件ID／續傳、連線限制及補送；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI47｜Webhook 服務：簽章、去重、防重放、投遞紀錄；簽章校驗、過期／重放拒絕、投遞紀錄；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI48｜外部服務轉接層：SMTP、TTS、翻譯、AI、推播等統一 Adapter；供應商故障隔離、免費優先、配額與付費開關；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI49｜SSO 整合：延續既有統一會員登入與 OIDC；網站／CMS／App 共用 SSO，既有 OIDC 相容；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI50｜Token 生命週期：驗證、更新、撤銷、金鑰輪替；Token 驗證、撤銷、更新、輪替及舊公鑰保留政策；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI51｜權限矩陣：統一 RBAC 與必要的資源層級授權；映射原矩陣、預設拒絕及資源層授權；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI52｜API Scope：最小權限及服務身分管理；服務身分隔離、scope 最小化；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI53｜資源存取控制：防止越權讀取、修改及刪除；物件與欄位越權、所有者／編輯／發布測試；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI54｜請求限流：依使用者、端點、服務及風險分級；分級限流、429及濫用測試；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI55｜API 輸入防護：Injection、Mass Assignment、SSRF 等；注入、批量賦值、SSRF 等負面測試；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI56｜跨來源安全：CORS、CSRF、可信來源與 Cookie 政策；CORS、CSRF、Cookie、可信來源驗證；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI57｜金鑰安全：加密保存、遮罩、輪替、禁止寫入 Git；秘密不入 Git／日誌、加密遮罩及授權輪替；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI58｜稽核追蹤：記錄敏感操作、設定異動及權限變更；敏感操作、設定與權限異動可追溯；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI59｜個資與敏感資料：最小蒐集、遮罩、留存、刪除政策；個資最小化、遮罩、留存與刪除驗證；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI60｜安全回歸：SAST、依賴漏洞、API 動態安全測試；SAST、SCA、動態API及發布阻斷問題關閉；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI61｜效能基線：實測延遲、吞吐量、CPU、RAM、I/O；真實新舊基線含併發、冷熱快取、資料量、期間、區域與資源；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI62｜查詢優化：排除 N+1、重複查詢、無限制查詢；查詢數、慢查詢、N+1及無限制查詢回歸；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI63｜連線池管理：PostgreSQL、Redis、HTTP 連線重用；連線上限、耗盡、回收與跨服務連線預算；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI64｜多層快取：CDN、API Cache、資料查詢快取；快取策略、私密排除與各層命中驗證；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI65｜快取一致性：精準失效、版本控制、發布事件同步；取消發布、撤權、文化限制變更後快取索引一致；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI66｜請求合併：Single Flight、重複請求消除；同鍵請求合併且不跨權限洩漏；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI67｜回應最佳化：欄位裁減、壓縮、分頁、條件式請求；欄位裁減、分頁、壓縮、條件請求及契約相容；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI68｜媒體流量分離：S3、CDN、授權下載與 Range Request；S3/CDN、簽署授權、Range與撤權驗證；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI69｜超時與取消：請求期限、Abort、資源釋放；逾時、取消、資源釋放與安全重試；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI70｜Circuit Breaker：外部服務故障隔離與降級；外部服務斷線／超時降級與半開恢復；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI71｜資源隔離：Worker CPU、RAM、併發及佇列配額；CPU/RAM、併發與佇列配額下核心API不被耗盡；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI72｜負載及容量驗證：壓力、尖峰、長時間負載及故障測試；尖峰、持續、故障負載與六項核准效能指標；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI73｜管理中心版面：緊湊型儀表板、資訊層級及分類；既有 CMS 內管理分類，17管理頁及7入口整合；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI74｜API 端點清單：搜尋、篩選、排序、版本及權限；資料表搜尋、篩選、排序、版本、權限、分頁；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI75｜API 詳細頁：契約、參數、回應範例、錯誤及使用統計；契約、參數、例、錯誤、統計與權限；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI76｜服務拓撲視覺化：服務節點、依賴與故障影響；真實依賴及故障影響、可讀與非3D替代；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI77｜API 效能圖表：延遲分布、流量、成功率及錯誤排行；真實 P50/P95/P99、流量、錯誤、單位、時間、缺測；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI78｜任務管理介面：即時進度、階段紀錄、取消、重試；真實 Worker 進度、重試、取消及安全重送；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI79｜錯誤追蹤介面：錯誤分類、Trace ID、關聯請求；Trace ID、關聯請求、遮罩與授權；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI80｜共用狀態元件：Loading、Empty、Error、Offline、Denied；所有 Loading/Empty/Error/Offline/Denied 及六種原示意狀態；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI81｜共用動效管理：沿用全站動畫管理器與 Motion Tokens；10動效規格、統一Motion Tokens、減少動效及無阻塞；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI82｜設定操作流程：即時驗證、變更預覽、衝突與復原；驗證、差異預覽、衝突、復原及敏感確認；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI83｜響應式與無障礙：深淺色、手機、平板、鍵盤與報讀；代表性寬度、深淺色、鍵盤、報讀、WCAG2.2 AA；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI84｜去除 AI 感：清除裝飾性卡片、空泛文案與重複介面；NAD01–28及原九站選型，無假資料、裝飾冗餘或假功能；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI85｜統一日誌：Structured Logging、敏感資料遮罩；結構化日誌及敏感資訊遮罩、留存；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI86｜指標監控：RED、USE、Worker、依賴服務指標；11類監控及 RED/USE 指標真實可核對；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI87｜分散式追蹤：OpenTelemetry、Trace ID、跨服務追蹤；跨服務 Trace ID 串接與取樣治理；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI88｜告警治理：異常分級、去重、抑制及復原通知；告警分級去重抑制、復原通知測試；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI89｜自動化測試：單元、整合、API、E2E；單元、整合、API、E2E及各端必要回歸；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI90｜故障注入測試：資料庫、快取、外部 API、Worker 中斷；資料庫／快取／外部／Worker故障注入及恢復；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI91｜新舊 API 比對：欄位、功能、權限、業務結果及相容性；新舊欄位、功能、權限、結果、客戶端相容比對；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI92｜重複程式清理：廢棄 API、服務、套件及失效排程；26類候選核對，先遷移、回歸與批准，舊相容層依正式證據退役；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI93｜持續整合：CI 契約、安全、品質及測試閘門；CI契約、安全、品質及測試閘門拒絕失敗版本；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI94｜正式切換準備：備份、相容性、部署鎖、切換演練；可還原備份、資料與API相容、部署鎖與演練；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI95｜正式部署及回滾：漸進發布、故障回退、版本紀錄；漸進發布、版本、資料相容與回滾演練及授權；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。
- [ ] BAPI96｜正式環境全量驗收：全站、CMS、App、API、資安及效能複驗；35項原驗收、全部適用散列閘門及正式站、CMS、Android、API、資安與效能複驗，iOS獨立未驗證；依 PLAN.md、ACCEPTANCE.md、acceptance.json 及適用完整附件驗收。

## 退役與正式複驗
第22項為登錄序號，P0 基礎後端前置，非第22順位；BAPI01–02依第19 LSI，BAPI03–12依第20 NSR與第21 DBM 實際架構/資料契約，非等整體工程全部正式完成才可開工。與INF及既有備份協同；安全、監控、效能基線及測試從首批開始。逐號 depends_on、P0/P1 為匯出建議，不得取代真實依賴。BAPI92 可先盤點及完成低風險安全清理、遷移準備，實際舊API/服務退役必須相容遷移、引用查驗、正式複驗、獨立核准及回滾能力；BAPI95 後先執行 BAPI96 的 PRODUCTION_REVERIFIED 子里程碑，僅證據不標 PASS，BAPI92 退役後 BAPI96 最終全量複驗與驗收，避免循環。
