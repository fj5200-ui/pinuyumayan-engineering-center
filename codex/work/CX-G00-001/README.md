# CX-G00-001｜唯讀工程就緒判定器

使用 Python 3.10 以上的標準庫。在工程管理庫根目錄執行。

```sh
python3 -B codex/work/CX-G00-001/readiness.py --root .
python3 -B -m unittest discover -s codex/work/CX-G00-001 -v
python3 codex/validate_handoff.py --root .
```

判定器將 JSON 寫到標準輸出。報告保留所有 `project_id` 與原工號、原任務記錄、來源路徑和依賴證據位置。工程明細提供 registry、master、原始 PLAN、驗收、引用及已登錄的補充文件的來源與 SHA-256。退出碼 `0` 表示報告已產生且沒有結構錯誤，仍可能有工項因階段、相依或資源受阻。退出碼 `1` 表示輸入無效、原工號不存在或依賴圖有結構錯誤。

## 判定方式

- `tasks` 中的 `dependency_ready` 依公開快照判定原工項整體相依是否滿足。合併 `depends_on`、`dependencies` 和獨立依賴檔的任務級邊，保留各來源。取消項保留在報告，並排除於有效工項數和候選。缺失、重複與循環會阻塞受影響的工項。有退役門檻的工項可另依原契約評估盤點等前置作業。
- 任務完成及正式複驗各自需要通過狀態、對應的驗證旗標及證據，並依原圖核對上游前置。具明確工號的契約前置需提供方登錄 `contract_verified: true` 及 `contract_evidence`。子里程碑需個別登錄 `VERIFIED` 與證據。工程群組、協作引用及共用責任候選保留供審查，無整工程完成門檻。
- `candidate_assessments` 對照總控當前範圍、手動交接狀態、來源綁定及 A–E 線契約。只有本次指定的 `CX-G00-001` 可產生 `CANDIDATE`。其餘交接記錄用於呈現排除原因。此版本的三個候選為 `INF-V2/INF-R111`、`CICD-V1.0/CICD25` 及 `NSR-V1.0/NSR89`。
- 公開快照中的候選可交由 UEO 進一步核對。正式施工需 UEO 查驗當前來源、適用閘門、授權、資源及實際租約，報告的 `authorized_to_dispatch`、`dispatch_performed`、`production_verified` 均為 `false`。原 PLAN 與散列要求完整保留，僅將可追溯的結構化相依轉為圖邊。原文合約的適用性和實證需逐項核驗。

## 離線資源測試

使用 `--resource-snapshot /path/to/resource-snapshot.json` 讀取去敏或合成佔用資料。範例模擬 E 線正在使用工程契約工作區。

```json
{
  "active_jobs": [
    {
      "lane": "E",
      "hosts": ["W1"],
      "resources": ["first-batch-contract-workspace"],
      "mode": "read_only"
    }
  ]
}
```

判定器比較線別租約範圍、契約列出的共用資源、同時工作上限和主機獨占上限。可用頂層 `"candidate_mode": "exclusive"` 檢查主機變更或高負載作業情境，預設為 `read_only`。省略快照時資源狀態為 `UNOBSERVED`，提供快照時為 `SUPPLIED_FOR_ANALYSIS`。兩種情況都需由 UEO 核對實際鎖與資源狀態。
