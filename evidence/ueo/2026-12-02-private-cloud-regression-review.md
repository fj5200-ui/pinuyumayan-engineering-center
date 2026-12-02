# G00 私有 Codex 測試修復獨立審查 — 2026-12-02 22:56–22:57 Asia/Taipei

核對私有 PR #3/#4 固定候選頭及基準，差異各只含原明確准入測試檔與候選收據。審查原始測試、實際業務程式、Web tsconfig 與 PR 差異；候選兩個測試檔以 Git blob SHA 逐一核對。W1 已驗初始來源的獨立工作副本（其後005A/005B只新增候選工具與收據），Node 24.22.1、非root、獨立網路命名空間、Node read-only permissions，無真實資料、正式網路、服務啟動、容器或部署。使用原來源重現兩缺失後，安裝精確候選測試檔重跑。

- 006A 原首頁測試4/5，真實 mock recorded URL 含 news_order=published 而原預期缺漏；修復後5/5，0 skip；另外兩組獨立暫存測試副本將 mock 記錄改為缺少 news_order 或 oldest，各正確出現唯一斷言失敗（4/5，exit1），恢復精確候選測試檔後核對一致。原並行3、請求順序、失敗釋放與active=0未削弱。
- 006B 原行程入口重現 ERR_MODULE_NOT_FOUND（Node訊息為 Cannot find package '@/lib'），原9案例未執行；候選透過實際tsconfig單一映射、限定父模組的短期解析hook及finally解除，12/12（原9+新增3）通過，0 skip。仍有MODULE_TYPELESS_PACKAGE_JSON警告，無須為此修改全站模組類型。初次日誌彙整斷言誤期待完整 '@/lib/catalog' 字串而非 Node 實際報錯的 '@/lib'；已讀原始日誌並核對實際錯誤，修正日誌核對，並非測試重試掩飾失敗。 
- 有效總控與契約審查租約下分別合併私有PR #3、#4，均已確認merged且main含精確兩候選測試檔。相較原派工main僅2個測試檔修改與2個收據新增。原始應用程式、正式設定、套件及鎖檔不變。
- 此為17/17候選測試、2/2反向驗證通過，非原全站268檔或203案例的完整重跑，未直接把選樣統計改成全站100%。原AQM/NEWS等工項正式完成數、G00_ONLY、維護、資料還原及所有適用writer/安全閘門不變。
