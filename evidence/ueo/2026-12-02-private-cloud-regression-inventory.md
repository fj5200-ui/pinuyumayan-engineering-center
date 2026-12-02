# G00 私有應用回歸盤點與測試缺失分流 — 2026-12-02

使用者轉交 Codex 執行摘要，私有 main 版本與已核對的 005A/005B 合併後版本相符。使用者報告共盤點268檔，其中 Web70/CMS14/API184，隔離執行52檔（45/3/4），202/203案例通過（Web174/175，含行程alias診斷；CMS20/20；API8/8）。另報告一個測試入口缺失，行程模型在暫存映射下原9案例通過。這是用戶提供的選樣測試摘要，不是獨立重跑、完整逐檔證據或正式覆蓋率。216檔未實測；不將診斷的9案例另外加總，不把未測項算通過。完整逐檔報告及原始日誌未提供本對話可直接讀取的連結。

UEO 固定版本唯讀核對：
- apps/web/tests/home-reading-behavior.test.mjs 的最後一組並行限制測試，舊預期新聞URL未含 news_order=published；實際 home-queries.ts 明確包含該參數；API content.ts 接受 published/oldest/updated，published 採 published_at 及 DESC。與 NEWS30/NEWS33 原契約一致（此處僅核對相關排序/同來源要求，不接受 NEWS30/33 全部驗收）。保留功能，不降低原測試。
- apps/web/src/features/journeys/journey-model.test.mjs 只為 ./journey-link 註冊解析 hook；journey-model.ts 另使用 @/lib/catalog，Web tsconfig paths @/* 對應 ./src/*；實際 catalog.ts 存在。因此入口解析缺漏有原始碼依據，非已證明的行程功能故障。不可用假 catalog 或跳過原9案例。
- AQM01/AQM02/AQM03/AQM04/AQM06 及原相關規格保留，明確限定候選測試修補，非整個正式階段放行。先前受限操作不得重試、轉交或規避。
- 006A、006B 為新獨立交接包，分別限定原首頁測試、原行程測試及各自測試候選路徑/收據。未修改應用程式、未執行新測試、未啟動服務或部署。原正式工項完成數不變，G00_ONLY 及其他必要閘門維持。
