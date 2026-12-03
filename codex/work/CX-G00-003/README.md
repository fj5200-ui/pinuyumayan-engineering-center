# CX-G00-003｜跨工程責任與介面就緒證據

本候選交接包依 `codex/QUEUE.json` 的 G00 範圍，引用公開原規格與去敏證據，供 UEO 查核提供方、消費方、責任邊界及待驗條件。

| 原工程／工號 | 映射檔 | 核對重點 |
| --- | --- | --- |
| INF-V2／INF-R03 | [INF-R03.json](mappings/INF-R03.json) | 主機、API、資料庫、快取及外部服務拓撲 |
| NSR-V1.0／NSR01 | [NSR01.json](mappings/NSR01.json) | 前後端、資料、服務、基礎設施與外部整合架構及單一責任 |
| DBM-V1.0／DBM01 | [DBM01.json](mappings/DBM01.json) | 舊資料庫盤點、結構目錄證據及資料契約 |
| BAPI-V1.0／BAPI01 | [BAPI01.json](mappings/BAPI01.json) | 現有 API、服務、容器、相依及呼叫方盤點 |
| OAPI-V1.0／OAPI06 | [OAPI06.json](mappings/OAPI06.json) | NSR25–32、BAPI01–96、原跨工程契約與個別共用責任候選 |

每份映射以 `original_task` 的工程 ID 和原工號定位權威 `tasks.json` 記錄。`sources` 引用完整原 `PLAN`、驗收、原附件清單等資料，`requirements` 將本工號適用要求連回原文件。各 `responsibilities` 記錄收錄全包唯一的 `interface`、具名提供方、消費方、證據 `scope` 與待驗 `pending`。`task_id: null` 表示原資料明示工程責任，具體工號尚待定位或核定。`unknowns` 保留目前欠缺的資訊，供 UEO 查證。

| `dependency_kind` | 判讀 |
| --- | --- |
| `contract_readiness` | 下游需要上游交付一項明確介面、契約或證據。 |
| `task_completion` | 保留本包原工號 `depends_on` 的既有任務前置。 |
| `production_verification` | 正式複驗需要核對的結果、環境或證據。 |
| `coordination` | 共同審查、責任分工、資源或階段協作。 |

`INF-R03.json` 的 `observed_l1_dependencies` 保存 L1 容器配置中觀察到的六條 URL 主機相依。`initial_z1_roles` 保存 G01 初始配置決議的十一項角色，包含 PostgreSQL/PostGIS、Valkey 與有界工作程序。完整運行依賴、存取權限、容量與復原仍待原階段核驗。

`OAPI06.json` 的 `audit_scope` 保留 104 個原工號。`related_contracts` 保留 24 筆原跨工程契約及其就緒狀態，`shared_owner_candidates` 保留原相依表明示的共用候選。這些清單保留原參照語意。OAPI06 的 `task_completion` 僅對應 OAPI01，其餘契約就緒、協作及正式複驗條件依各自原規格核對。

## NSR01 邏輯架構

依原 PLAN 的分層，實線表示規劃中的呼叫或存取方向。各層的責任工程與待驗條件見 [NSR01 映射](mappings/NSR01.json)。初始物理落點見 [總控配置決議](../../../control/G00-INITIAL-PHYSICAL-PLACEMENT.json)。

```mermaid
flowchart TD
    Client["客戶端<br/>Web 前台、CMS、Android、iOS"] --> Edge["Cloudflare 邊緣<br/>DNS、CDN、安全策略、公開快取"]
    Edge --> Gateway["統一 API Gateway<br/>路由、驗證、權限、限流、版本"]
    Gateway --> Domain["領域模組<br/>文化、地圖、影音、族語、活動、消息<br/>會員、社群、私訊、通知、內容整合、支援"]
    Domain --> Shared["共用服務<br/>SSO、內容關聯、搜尋與推薦、媒體、即時通訊、快取同步"]
    Domain --> Queue["領域事件與持久化任務佇列"]
    Queue --> Workers["獨立背景工作程序"]
    Shared --> Data["資料層<br/>PostgreSQL/PostGIS、Redis 相容快取、S3、搜尋索引"]
    Workers --> Data
    Shared --> Adapter["外部服務閘道與供應商 adapter"]
    Adapter --> Providers["外部供應商及既有授權整合"]
    Ops["橫向治理<br/>監控、日誌、稽核、備份、CI/CD、GitHub 總控"] -.-> Gateway
    Ops -.-> Workers
    Ops -.-> Data
```

## 重現測試

從管理庫根目錄以 Python 3.10 以上執行。

```sh
python3 codex/validate_handoff.py --root .
python3 codex/work/CX-G00-003/validate_map.py --root .
python3 -B -m unittest discover -s codex/work/CX-G00-003 -v
```

校驗器會查核原工號、來源檔、介面重複、相依種類、原任務前置、初始拓撲與 OAPI 原始參照範圍。負向測試在暫存目錄修改候選映射。校驗結果 `STRUCTURE_VALID` 表示本機契約結構與公開參照通過檢查。UEO 仍須比對原始私有程式、私下保存的完整盤點、實際呼叫與權限、完整獨立還原以及原發布閘門，才可核定原工項。
