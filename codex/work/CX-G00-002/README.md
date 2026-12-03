# CX-G00-002｜G00 驗收證據覆蓋檢查

本包供 UEO E 線複核 `AQM-V1.0 / AQM01` 與 `INF-V2 / INF-R111`。檢查器以管理庫的原規格和公開去敏紀錄為基準，輸出證據所覆蓋的範圍、來源或版本不符之處，以及仍須核對的閘門。報告供 UEO 核驗及裁定。 [派工佇列](../../QUEUE.json) · [交接契約](../../CONTRACT.md) · [G00 多線契約](../../../control/G00-MULTILANE-DISPATCH.json)

## 重跑檢查

在 PR 分支的 Git 工作目錄根目錄使用 Python 3.10+、Git 與 Python 標準庫。開始前先確認本機已取得可信、最新的管理庫 `origin/main`。UEO 複驗歷史快照時，可指定同一管理庫經核對的 `main` 完整 commit SHA。基準須同時為 `origin/main` 與工作分支 `HEAD` 的祖先。檢查器只使用本機 Git 資料，核對基準與工作分支的提交、暫存區及工作目錄差異，包含 Git 顯示的未追蹤檔案。允許的變更範圍為 `codex/work/CX-G00-002/` 及本包的候選收據。 [候選收據](../../results/CX-G00-002.json)

```sh
python3 codex/validate_handoff.py --root .
python3 -B codex/work/CX-G00-002/check_evidence.py --root .
python3 -B -m unittest discover -s codex/work/CX-G00-002 -v
```

第二條命令將 JSON 印至標準輸出。退出碼 `0`（`REVIEW_REQUIRED`）表示檢查輸入和公開快照的對照成功，仍須處理報告所列缺口。`1`（`CHECK_FAILED`）表示輸入聲明無效、受保護檔案有變更，或缺少必要的版本或機器可讀紀錄與來源對照。`2` 表示命令列參數錯誤。首條命令另行檢查交接契約與原工號的結構。

需要查核待審證據聲明時，以 `--claims` 提供 JSON 陣列。每筆請填原閘門鍵、庫內公開證據路徑、該紀錄所屬的精確版本和證據覆蓋範圍。請將臨時輸入存於工作目錄之外，或本包允許的目錄內。例如把下列陣列存到 `/tmp/cx-g00-002-claims.json` 後執行命令。

```json
[
  {
    "gate": "inf-source-audit",
    "evidence_path": "evidence/ueo/2026-12-02-1315.md",
    "version": "f85f7c757a79fd4a7fa860cb1616db1d243e7a85",
    "scope": "source_structure"
  },
  {
    "gate": "g00-audio-restore",
    "evidence_path": "evidence/ueo/2026-12-02-2222.md",
    "version": "9d2411bf1d97ac82d9cfb20d94a7105352d00dbef3fca41a6b59608141feeb20",
    "scope": "partial_restore"
  }
]
```

```sh
python3 -B codex/work/CX-G00-002/check_evidence.py --root . --baseline-ref origin/main --claims /tmp/cx-g00-002-claims.json
```

管理庫基準、歷史工程稽核所取的 `main`、實際建置的應用程式來源，以及還原清冊版本各有來源。以同一證據所屬的版本比對。上例為 `f64c68f` 基準下的工程目錄結構稽核和音檔部分還原。基準前進後，從當次校驗輸出的閘門列取得 `evidence_path`、`version` 和 `scope`。2026-12-02 15:22 的公開證據另可用 `aqm-test-inventory` / `inventory_sample` 和 `g00-isolated-build` / `isolated_build` 查核，兩者皆引用 `evidence/ueo/2026-12-02-1522.md`，應用程式來源 commit 為 `7800c285f16c8de4633de32360ceb9b84ac5f5cf`。 [建置與依賴基線](../../../control/G00-BUILD-AND-DEPENDENCY-BASELINE.json) · [工程來源稽核](../../../control/G00-SOURCE-CONTRACT-AUDIT.json) · [G00 缺口紀錄](../../../control/G00-ISSUE-DISPOSITION.json)

音檔閘門從同一可信 Git 提交讀取 `master.runtime_checkpoint.corpus_crosshost_restore` 與 disposition 的 `audio_restore`。兩者必須連到同一份 `evidence/ueo/` 下具日期及輪次的公開報告。校驗會交叉核對清冊 SHA-256 和總量、收據 SHA-256、實際讀回、批次與監測紀錄。分步提交造成的連結分歧、報告錯版、未辨識的正文格式或監測狀態皆須複核。已知傳輸後取樣、未確認重疊及提前停止的部分取樣都保留其限制，對應的 `source_protection_verified` 為 `false`。 [UEO R2 退修意見](https://github.com/fj5200-ui/pinuyumayan-engineering-center/pull/1#pullrequestreview-6152841326)

## G00 測試矩陣

| 測試輸入 | 預期結果 |
| --- | --- |
| 管理庫公開紀錄及一致的範圍聲明 | `REVIEW_REQUIRED`，保留人工核驗項 |
| 證據缺檔、空標記或還原數值與實際讀回紀錄不符 | `EVIDENCE_MISSING` |
| 連續可信輪次分別連到各自版本的報告與收據 | `REVIEW_REQUIRED`，保留各輪次的監測限制 |
| master 與 disposition 連到不同輪次、錯版收據或清冊，以及監測區間不一致 | `EVIDENCE_MISSING` |
| 範圍適用但來源版本錯誤 | `VERSION_MISMATCH` |
| 隔離建置冒稱正式，局部還原冒稱全量，或部分監測冒稱完整來源保護 | `SCOPE_UNSUPPORTED` |
| 證據聲明自填完成欄位或重複登錄同一閘門 | `INVALID_CLAIMS` |
| 候選分支同步竄改登錄與總控的完成數 | `PROTECTED_SOURCE_CHANGED` |
| 嘗試把候選分支自己當成可信基準 | `BASELINE_UNAVAILABLE` |

## 原驗收與待核實證

- **`AQM01` 全站測試資產盤點。** 原驗收要求測試腳本、測試工具、測試資料、CI/CD、測試報告和未完成項目的完整清冊。原任務屬 B01，無本地前置相依。公開證據盤點了 361 個測試及支援來源檔，其中 268 個具測試檔名。Web、CMS、API 通過建置和型別檢查。追加的回歸呼叫被工具阻擋，無對應執行結果。UEO 仍須透過核准的來源取得版本相符且涵蓋六類項目的完整清冊，核對必要案例與需求的雙向追蹤和原始執行結果。`AQM-AC01`、`AQM-AC02`、`AQM-AC12`、`AQM-AC15` 和 `AQM-GATE01` 涉及追蹤、證據、未驗項目及覆蓋。空的測試案例和追蹤索引仍待填實證，iOS 的既定暫緩項目須維持獨立未驗記錄。 [原任務](../../../projects/AQM-V1.0/tasks.json) · [原 PLAN](../../../projects/AQM-V1.0/PLAN.md) · [原驗收](../../../projects/AQM-V1.0/ACCEPTANCE.md) · [原相依](../../../projects/AQM-V1.0/dependencies.json) · [原引用](../../../projects/AQM-V1.0/references.json) · [公開建置與盤點紀錄](../../../evidence/ueo/2026-12-02-1522.md)
- **`INF-R111` GitHub 工程中心整合。** 原驗收要求納管全部工程規格、相依性、狀態及驗收證據。原任務屬 B06，容許前期同步核對，無本地前置相依。目前登錄為 `IN_PROGRESS`，實作與正式複驗均未驗證。12:03 紀錄核對 30 工程、2,780 有效工項及 10,794 條本地相依邊。13:15 紀錄另核對 302 個來源 blob、258 條登錄路徑、10 份相依檔、840 條鏡像列、219 筆跨工程契約及 1,227 筆協作或責任候選引用。UEO 仍須逐一核定原規格語意、首批實際契約、唯一責任與 writer 生效證據，並對照後續 `main` 的實際差異。 [原任務與相依](../../../projects/INF-V2/tasks.json) · [原 PLAN](../../../projects/INF-V2/PLAN.md) · [原驗收](../../../projects/INF-V2/ACCEPTANCE.md) · [原引用](../../../projects/INF-V2/references.json) · [12:03 紀錄](../../../evidence/ueo/2026-12-02-1203.md) · [13:15 紀錄](../../../evidence/ueo/2026-12-02-1315.md)

## UEO 核對清單

- 以 PR 實際 base/head、候選 commit、變更路徑及去敏收據核對寫入邊界。實作、正式複驗和原驗收各自依正式來源計數。所核對的 `main` 快照登錄 30 工程、2,780 有效工項、904 原驗收、8 取消項，已登錄實作、正式複驗及原驗收通過均為 0。 [工程登錄](../../../registry.json) · [UEO 總控](../../../control/master.json)
- 核對還原的資產類型、來源清冊、獨立目標、實際讀回與原要求。22:22 輪次核對九批音檔收據及讀回，確認 4,342 / 49,535 個檔案、614,593,284 bytes，餘 45,193 個檔案。來源取樣與傳輸只重疊 UTC epoch 1796221571–1796221573。8,842 份 TTS 記錄是備份主機內的獨立目錄檔案層還原。全量音檔、適用私人資產與完整來源保護仍待原驗收實證。 [G00 缺口紀錄](../../../control/G00-ISSUE-DISPOSITION.json) · [22:22 音檔還原紀錄](../../../evidence/ueo/2026-12-02-2222.md)
- 確認受保護 SSO/MFA 路徑、正式配置與 DB 角色綁定、實際消費者與執行器、公告進度及 L1 可逆生效和回滾證據。正式 writer 核對應包含適用資源的實際生效鎖和 fencing。現有 A/E 兩線紀錄覆蓋獨立租約並存及衝突拒絕。 [G00 缺口紀錄](../../../control/G00-ISSUE-DISPOSITION.json) · [A/E 實測紀錄](../../../evidence/ueo/2026-12-02-1934-multilane.md)
- 留存先前工具拒絕和目前資安證據缺口，依總控記錄的階段與受影響作業確認適用的安全控制及風險。受影響的正式發布、公開曝露和高風險操作仍須取得當前適用風險與支援證據。 [CVE 階段閘門](../../../control/CVE-GATE-SCOPE.json)
- 重跑測試矩陣，對照缺證據、錯誤版本、隔離結果聲稱正式、局部還原聲稱全量、虛增完成度各項負向案例。候選 JSON 只記錄本次公開對照和待驗範圍。UEO 依仍適用的原驗收、正式權限與鎖裁定原工項和 G00 狀態。 [總控流程](../../../MASTER-CONTROL.md) · [工程協議](../../../ORCHESTRATOR.md)
