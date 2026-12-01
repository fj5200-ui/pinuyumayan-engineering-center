# DBM V1.0 全量驗收
## 十二、資料遷移完整性驗收
每筆來源資料均須具有明確的最終處理狀態。
**S = M + D + E + Q**
| 代號 | 說明 |
|---|---|
| S | 應處理的來源資料總數 |
| M | 成功遷移的來源資料數 |
| D | 經審核合併的重複來源資料數 |
| E | 依規則核准排除的來源資料數 |
| Q | 尚待解決的隔離資料數 |
上述分類必須互斥，以來源紀錄為統計基準。新舊模型可能存在一對多或多對一轉換，因此不能僅以新舊資料表筆數相同認定遷移成功。
正式切換前，所有應遷移資料的未解決隔離筆數必須歸零，並額外核對目標資料的完整性、轉換正確性及關聯有效性。
| 驗收項目 | 通過條件 |
|---|---|
| 來源資料追蹤 | 每筆正式資料均有處理紀錄 |
| 資料映射 | 新舊 ID 可追溯 |
| 外鍵完整性 | 無非預期孤立資料 |
| 媒體完整性 | 有效媒體引用及物件一致 |
| 會員認證 | 相容帳號可正常登入，例外有明確處理方案 |
| 權限安全 | 無越權及未授權內容公開 |
| 族語資料 | 方言、語料、翻譯、音檔正確對應 |
| 內容關聯 | 所有正式關聯正確建立 |
| 舊網址相容 | 有效舊網址保留或正確重新導向 |
| 增量同步 | 無未處理的正式資料異動 |
| 重複執行 | 不造成非預期重複資料 |
| 備份還原 | 實際完成獨立還原 |
| 回滾能力 | 完成切換失敗與新端寫入復原演練 |
| 正式環境 | 所有必要功能全量驗收通過 |

### 原6項效能基準

| 指標 | 初始目標 |
|---|---|
| 核心索引查詢 P95 | ≤ 100 ms |
| 一般讀取 API P95 | ≤ 300 ms |
| 有效正式資料核對 | 100% |
| 未解決完整性錯誤 | 0 筆 |
| 磁碟預留空間 | ≥ 30% |
| 必要功能回歸驗收 | 100% |
以上為初始工程目標，並非實測結果。須配合資料量、查詢類型、硬體配置、併發數及測試環境建立正式基準。
禁止為達到效能數值而省略權限檢查、資料完整性驗證或限制既有正式功能。

## 十一、備份與災難復原
| 項目 | 建議規格 |
|---|---|
| 每日備份 | 自動執行完整或差異備份 |
| WAL 歸檔 | 持續歸檔並監控積壓 |
| 異地備份 | S3 與獨立備份主機 |
| 每週驗證 | 自動完整性及可讀性檢查 |
| 每月演練 | 獨立環境實際還原 |
| 日常 RPO | 初始目標不超過 5 分鐘 |
| 日常 RTO | 初始目標不超過 60 分鐘 |
| 正式遷移 | 凍結寫入及最終同步後達成零已確認寫入遺失 |
| 舊資料保存 | 正式切換後至少保留 30 日，須符合保存及隱私政策 |
PITR 必須具備有效的基礎備份與連續 WAL 歸檔，並實際驗證可以還原至指定時間點，不能僅以備份檔案存在視為通過。

## 補充分項閘門（落實原規格）
1. 重置前：與已授權 W1/Z1 備份工程及 LSI/INF 共用來源清冊、雜湊、獨立還原、實際容量及授權證據；不得把 Git 登錄視為備份成功。保留 L1 正式服務、S3、Android/備份主機。
2. 資料保全：原始備份不可任意修改；不可直接寫入唯一正式來源；新舊 ID、映射版本、批次檢查點、例外、審核及 S=M+D+E+Q 可稽核；Q=0，目標轉換、關聯、權限另驗。
3. 權限與文化：密碼保持安全雜湊；個資、私訊、金鑰、文化敏感資料、授權、保留及刪除狀態全量保護；不以相似名稱合併不同文化或方言；公開 repo 只存去識別化規格及證據。
4. 正式前：全量演練、增量新增修改刪除、Schema/Sequence 核對、最新寫入水位、實際壓測、各平台及前後台回歸、有效備份與 PITR、實際回滾演練、全域部署鎖/Schema 鎖/遷移鎖及明確授權。
5. 切換：停止舊端寫入、最終同步、無已確認寫入遺失、正式切換後全量複驗；不能僅以 DNS 或應用回滾取代資料回滾；舊端仍在保留期可恢復，新端已寫入需保全及核對。
6. 退役：獨立保留期（原建議至少30日且符合保存及隱私政策）、無依賴證據、正式複驗、復原驗收、必要授權，才可退役；禁止先刪再遷移。
7. 實際證據：全部72項逐項驗收、14條原驗收、6項效能目標、9項備份復原要求與各節散列規格；未驗證、失敗與阻塞分列，Android實際建置/資料驗收，iOS既定暫緩分列NOT_VERIFIED，不以部分通過冒稱正式完成。
## 逐項工程驗收（全部待驗）
- DBM01 全資料庫盤點：盤點所有資料庫、資料表、欄位、索引、觸發器、函式及擴充套件；依 PLAN.md 全部適用原規格、ACCEPTANCE.md、acceptance.json 與真實可追溯證據逐項驗收。
- DBM02 資料量盤點：統計資料筆數、資料表容量、索引容量及成長速度；依 PLAN.md 全部適用原規格、ACCEPTANCE.md、acceptance.json 與真實可追溯證據逐項驗收。
- DBM03 資料使用追蹤：確認各資料表對應的前台、後台、API 與背景服務；依 PLAN.md 全部適用原規格、ACCEPTANCE.md、acceptance.json 與真實可追溯證據逐項驗收。
- DBM04 重複結構盤點：找出用途相同、重複建立及歷史遺留的資料表；依 PLAN.md 全部適用原規格、ACCEPTANCE.md、acceptance.json 與真實可追溯證據逐項驗收。
- DBM05 無效資料盤點：辨識測試資料、孤立資料、空白資料及失效內容；依 PLAN.md 全部適用原規格、ACCEPTANCE.md、acceptance.json 與真實可追溯證據逐項驗收。
- DBM06 媒體資產盤點：核對圖片、影音、族語音檔、附件與物件儲存位置；依 PLAN.md 全部適用原規格、ACCEPTANCE.md、acceptance.json 與真實可追溯證據逐項驗收。
- DBM07 資料字典建置：建立欄位用途、型別、來源、關聯及敏感程度文件；依 PLAN.md 全部適用原規格、ACCEPTANCE.md、acceptance.json 與真實可追溯證據逐項驗收。
- DBM08 遷移資格審核：確認正式備份、檔案校驗、還原測試及資料來源完整性；依 PLAN.md 全部適用原規格、ACCEPTANCE.md、acceptance.json 與真實可追溯證據逐項驗收。
- DBM09 PostgreSQL 架構重建：建立正式資料庫及開發、測試隔離環境；依 PLAN.md 全部適用原規格、ACCEPTANCE.md、acceptance.json 與真實可追溯證據逐項驗收。
- DBM10 Schema 領域化：依業務領域劃分資料模型與存取權限；依 PLAN.md 全部適用原規格、ACCEPTANCE.md、acceptance.json 與真實可追溯證據逐項驗收。
- DBM11 主鍵統一：統一識別碼規範，建立新舊 ID 對照表；依 PLAN.md 全部適用原規格、ACCEPTANCE.md、acceptance.json 與真實可追溯證據逐項驗收。
- DBM12 欄位命名統一：統一資料表、欄位、時間及狀態命名規則；依 PLAN.md 全部適用原規格、ACCEPTANCE.md、acceptance.json 與真實可追溯證據逐項驗收。
- DBM13 資料型別優化：修正不合理型別、時間格式及過度使用 JSON 的問題；依 PLAN.md 全部適用原規格、ACCEPTANCE.md、acceptance.json 與真實可追溯證據逐項驗收。
- DBM14 資料約束重建：建立外鍵、唯一值、必要欄位與業務條件約束；依 PLAN.md 全部適用原規格、ACCEPTANCE.md、acceptance.json 與真實可追溯證據逐項驗收。
- DBM15 資料生命週期：統一草稿、審核、發布、封存、刪除及復原規則；依 PLAN.md 全部適用原規格、ACCEPTANCE.md、acceptance.json 與真實可追溯證據逐項驗收。
- DBM16 Schema 版本管理：所有結構異動納入 Git 與可追蹤 Migration；依 PLAN.md 全部適用原規格、ACCEPTANCE.md、acceptance.json 與真實可追溯證據逐項驗收。
- DBM17 文化內容模型：文化主題、人物故事、歷史、祭儀、知識與來源；依 PLAN.md 全部適用原規格、ACCEPTANCE.md、acceptance.json 與真實可追溯證據逐項驗收。
- DBM18 部落地理模型：部落、景點、行政區、地理座標、別名及空間關聯；依 PLAN.md 全部適用原規格、ACCEPTANCE.md、acceptance.json 與真實可追溯證據逐項驗收。
- DBM19 影音典藏模型：音訊、影片、專輯、歌謠、播放清單、授權及媒體來源；依 PLAN.md 全部適用原規格、ACCEPTANCE.md、acceptance.json 與真實可追溯證據逐項驗收。
- DBM20 族語學習模型：四方言、單詞、例句、翻譯、發音、音檔及學習紀錄；依 PLAN.md 全部適用原規格、ACCEPTANCE.md、acceptance.json 與真實可追溯證據逐項驗收。
- DBM21 活動消息模型：活動日期、地點、主辦單位、報名及活動狀態；依 PLAN.md 全部適用原規格、ACCEPTANCE.md、acceptance.json 與真實可追溯證據逐項驗收。
- DBM22 最新消息模型：新聞內容、精選、分類、標籤、來源及發布排程；依 PLAN.md 全部適用原規格、ACCEPTANCE.md、acceptance.json 與真實可追溯證據逐項驗收。
- DBM23 會員與認證模型：會員、身分、角色、權限、登入及安全紀錄；依 PLAN.md 全部適用原規格、ACCEPTANCE.md、acceptance.json 與真實可追溯證據逐項驗收。
- DBM24 社群互動模型：貼文、限時動態、留言、追蹤、收藏、通知、私人訊息及檢舉；依 PLAN.md 全部適用原規格、ACCEPTANCE.md、acceptance.json 與真實可追溯證據逐項驗收。
- DBM25 統一內容識別：建立共用內容識別層及各領域專屬資料模型；依 PLAN.md 全部適用原規格、ACCEPTANCE.md、acceptance.json 與真實可追溯證據逐項驗收。
- DBM26 內容關聯引擎：建立文化、部落、影音、族語、活動及消息間的關聯；依 PLAN.md 全部適用原規格、ACCEPTANCE.md、acceptance.json 與真實可追溯證據逐項驗收。
- DBM27 統一分類與標籤：移除各模組重複分類及標籤架構；依 PLAN.md 全部適用原規格、ACCEPTANCE.md、acceptance.json 與真實可追溯證據逐項驗收。
- DBM28 統一媒體資產：各模組共同引用媒體庫，不重複上傳與儲存；依 PLAN.md 全部適用原規格、ACCEPTANCE.md、acceptance.json 與真實可追溯證據逐項驗收。
- DBM29 統一收藏機制：網站與 App 使用同一套收藏資料模型；依 PLAN.md 全部適用原規格、ACCEPTANCE.md、acceptance.json 與真實可追溯證據逐項驗收。
- DBM30 統一使用者偏好：部落偏好、內容偏好、方言、語言及個人設定；依 PLAN.md 全部適用原規格、ACCEPTANCE.md、acceptance.json 與真實可追溯證據逐項驗收。
- DBM31 推薦演算法資料層：瀏覽、收藏、關注及偏好權重，支援可關閉及重置；依 PLAN.md 全部適用原規格、ACCEPTANCE.md、acceptance.json 與真實可追溯證據逐項驗收。
- DBM32 系統配置整合：統一首頁配置、CMS 配置、外部服務、功能開關及排程設定；依 PLAN.md 全部適用原規格、ACCEPTANCE.md、acceptance.json 與真實可追溯證據逐項驗收。
- DBM33 資料映射引擎：建立舊資料表與新資料模型的欄位對應；依 PLAN.md 全部適用原規格、ACCEPTANCE.md、acceptance.json 與真實可追溯證據逐項驗收。
- DBM34 ETL 遷移管線：建立擷取、轉換、載入及驗證流程；依 PLAN.md 全部適用原規格、ACCEPTANCE.md、acceptance.json 與真實可追溯證據逐項驗收。
- DBM35 資料清洗：處理格式異常、空值、不合法資料及文字編碼；依 PLAN.md 全部適用原規格、ACCEPTANCE.md、acceptance.json 與真實可追溯證據逐項驗收。
- DBM36 重複資料辨識：依來源識別碼、內容特徵與關聯判定重複資料；依 PLAN.md 全部適用原規格、ACCEPTANCE.md、acceptance.json 與真實可追溯證據逐項驗收。
- DBM37 媒體遷移：核對 S3 物件、檔案雜湊、媒體路徑及資料庫引用；依 PLAN.md 全部適用原規格、ACCEPTANCE.md、acceptance.json 與真實可追溯證據逐項驗收。
- DBM38 遷移任務管理：支援分批執行、暫停、續傳、檢查點及重試；依 PLAN.md 全部適用原規格、ACCEPTANCE.md、acceptance.json 與真實可追溯證據逐項驗收。
- DBM39 增量資料同步：遷移期間同步正式站新增、修改及刪除紀錄；依 PLAN.md 全部適用原規格、ACCEPTANCE.md、acceptance.json 與真實可追溯證據逐項驗收。
- DBM40 衝突與異常處理：建立隔離區、人工審核、差異比較及重跑機制；依 PLAN.md 全部適用原規格、ACCEPTANCE.md、acceptance.json 與真實可追溯證據逐項驗收。
- DBM41 資料管理中心：重構資料庫概覽、容量、資料量及健康狀態；依 PLAN.md 全部適用原規格、ACCEPTANCE.md、acceptance.json 與真實可追溯證據逐項驗收。
- DBM42 資料字典介面：提供資料表、欄位、資料型別及用途查詢；依 PLAN.md 全部適用原規格、ACCEPTANCE.md、acceptance.json 與真實可追溯證據逐項驗收。
- DBM43 視覺化關聯管理：圖形化呈現文化、部落與跨模組內容關聯；依 PLAN.md 全部適用原規格、ACCEPTANCE.md、acceptance.json 與真實可追溯證據逐項驗收。
- DBM44 資料映射編輯器：顯示來源欄位、目標欄位及轉換規則；依 PLAN.md 全部適用原規格、ACCEPTANCE.md、acceptance.json 與真實可追溯證據逐項驗收。
- DBM45 遷移進度儀表板：即時呈現進度、處理速率、失敗筆數及工作狀態；依 PLAN.md 全部適用原規格、ACCEPTANCE.md、acceptance.json 與真實可追溯證據逐項驗收。
- DBM46 資料差異比較：並列顯示新舊資料、衝突欄位及修改內容；依 PLAN.md 全部適用原規格、ACCEPTANCE.md、acceptance.json 與真實可追溯證據逐項驗收。
- DBM47 統一批量操作：批量修改、分類、關聯、匯入、匯出及審核；依 PLAN.md 全部適用原規格、ACCEPTANCE.md、acceptance.json 與真實可追溯證據逐項驗收。
- DBM48 資料異常中心：集中處理孤立資料、重複資料、缺失欄位及失效媒體；依 PLAN.md 全部適用原規格、ACCEPTANCE.md、acceptance.json 與真實可追溯證據逐項驗收。
- DBM49 索引策略重構：依實際查詢建立 B-tree、GIN、GiST 等適當索引；依 PLAN.md 全部適用原規格、ACCEPTANCE.md、acceptance.json 與真實可追溯證據逐項驗收。
- DBM50 查詢效能優化：分析慢查詢、執行計畫及 N+1 查詢；依 PLAN.md 全部適用原規格、ACCEPTANCE.md、acceptance.json 與真實可追溯證據逐項驗收。
- DBM51 資料庫連線池：統一連線管理、連線上限與逾時策略；依 PLAN.md 全部適用原規格、ACCEPTANCE.md、acceptance.json 與真實可追溯證據逐項驗收。
- DBM52 快取系統統一：移除重複快取層，建立失效及更新機制；依 PLAN.md 全部適用原規格、ACCEPTANCE.md、acceptance.json 與真實可追溯證據逐項驗收。
- DBM53 全站搜尋優化：整合中文、族語、別名、分類及地理搜尋；依 PLAN.md 全部適用原規格、ACCEPTANCE.md、acceptance.json 與真實可追溯證據逐項驗收。
- DBM54 大型資料表治理：評估訊息、紀錄及事件資料的分割與封存；依 PLAN.md 全部適用原規格、ACCEPTANCE.md、acceptance.json 與真實可追溯證據逐項驗收。
- DBM55 自動維護機制：Autovacuum、統計資訊更新及資料膨脹監控；依 PLAN.md 全部適用原規格、ACCEPTANCE.md、acceptance.json 與真實可追溯證據逐項驗收。
- DBM56 資源使用優化：降低 CPU、RAM、磁碟 I/O 與無效背景查詢；依 PLAN.md 全部適用原規格、ACCEPTANCE.md、acceptance.json 與真實可追溯證據逐項驗收。
- DBM57 資料庫權限隔離：應用程式、管理員、備份及背景服務獨立權限；依 PLAN.md 全部適用原規格、ACCEPTANCE.md、acceptance.json 與真實可追溯證據逐項驗收。
- DBM58 敏感資料保護：個資、私人訊息、密碼雜湊及外部服務金鑰保護；依 PLAN.md 全部適用原規格、ACCEPTANCE.md、acceptance.json 與真實可追溯證據逐項驗收。
- DBM59 資料操作稽核：紀錄操作者、操作原因、異動內容與時間；依 PLAN.md 全部適用原規格、ACCEPTANCE.md、acceptance.json 與真實可追溯證據逐項驗收。
- DBM60 自動備份管理：完整備份、增量備份、異地保存及保存期限；依 PLAN.md 全部適用原規格、ACCEPTANCE.md、acceptance.json 與真實可追溯證據逐項驗收。
- DBM61 PITR 時間點復原：建置 WAL 歸檔與指定時間點復原能力；依 PLAN.md 全部適用原規格、ACCEPTANCE.md、acceptance.json 與真實可追溯證據逐項驗收。
- DBM62 備份完整性驗證：自動校驗、獨立還原測試及備份異常告警；依 PLAN.md 全部適用原規格、ACCEPTANCE.md、acceptance.json 與真實可追溯證據逐項驗收。
- DBM63 災難復原演練：模擬資料庫故障、磁碟故障及誤刪資料；依 PLAN.md 全部適用原規格、ACCEPTANCE.md、acceptance.json 與真實可追溯證據逐項驗收。
- DBM64 個資與文化資料治理：資料保存期限、刪除申請、文化敏感內容及存取限制；依 PLAN.md 全部適用原規格、ACCEPTANCE.md、acceptance.json 與真實可追溯證據逐項驗收。
- DBM65 測試環境遷移演練：全量資料遷移及流程重複執行測試；依 PLAN.md 全部適用原規格、ACCEPTANCE.md、acceptance.json 與真實可追溯證據逐項驗收。
- DBM66 資料完整性驗收：來源、目標、排除、合併及異常資料全量核對；依 PLAN.md 全部適用原規格、ACCEPTANCE.md、acceptance.json 與真實可追溯證據逐項驗收。
- DBM67 前後台功能回歸：驗證所有網站與 CMS 功能使用新資料模型；依 PLAN.md 全部適用原規格、ACCEPTANCE.md、acceptance.json 與真實可追溯證據逐項驗收。
- DBM68 原生 App 資料驗收：驗證登入、同步、內容、收藏、通知及社群資料；依 PLAN.md 全部適用原規格、ACCEPTANCE.md、acceptance.json 與真實可追溯證據逐項驗收。
- DBM69 壓力與穩定性測試：模擬高併發、批量匯入及背景任務；依 PLAN.md 全部適用原規格、ACCEPTANCE.md、acceptance.json 與真實可追溯證據逐項驗收。
- DBM70 正式切換與回滾：建立切換鎖、最終同步、寫入隔離及回滾程序；依 PLAN.md 全部適用原規格、ACCEPTANCE.md、acceptance.json 與真實可追溯證據逐項驗收。
- DBM71 舊系統退役：確認無依賴後，移除舊資料庫服務及重複元件；依 PLAN.md 全部適用原規格、ACCEPTANCE.md、acceptance.json 與真實可追溯證據逐項驗收。
- DBM72 正式環境最終驗收：完成正式環境複驗、工程紀錄及維運交接；依 PLAN.md 全部適用原規格、ACCEPTANCE.md、acceptance.json 與真實可追溯證據逐項驗收。

## B07 子里程碑交接補充
第21項為登錄分類，P0底層前置；原九類七批完整保留，逐號 depends_on 為匯出建議。第20項 NSR-V1.0 已核對登錄，實際領域服務及資料庫架構契約仍待施工與核定；不得將登錄視為通過。DBM01–08及必要備份、安全、效能基線、版本治理前置先協同 LSI/INF；備份/權限/文化及個資保護不可等第五批才開始。所有正式切換、退役等高風險操作另需授權及有效鎖。B07 的機器依賴：DBM70 切換後可先執行 DBM72 的正式環境複驗子里程碑 PRODUCTION_REVERIFIED（僅證據，不提前將 DBM72 標 PASS）；DBM71 依賴 DBM70 及該子里程碑、保留期、無依賴、獨立復原和退役批准；DBM72 最終完成依賴 DBM70、DBM71 與所有必驗項通過，完成退役後交接，不形成循環或將部分通過冒稱完成。
