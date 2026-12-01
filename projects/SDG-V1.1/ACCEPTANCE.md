# SDG V1.1｜完整驗收

原對話25條中24有效、1取消（SDG-AC08，歷史原文保留）；不得縮減其他驗收。全部適用規格、逐工號與附加閘門須驗證。初始0/24、0/88正式驗收。原清單狀態與ID見 acceptance.json。

### 身分與應用安全
- [ ] 全部受保護路由完成身分及資源層級授權測試
- [ ] 不存在已知重大可利用漏洞或未修復的嚴重安全缺失
- [ ] 管理員 MFA、權限撤銷及工作階段安全通過
- [ ] 檔案上傳、Webhook、外部請求及即時通訊防護通過
- [ ] 正式環境不存在外洩金鑰及非必要測試入口

### 資料與隱私治理
- [ ] 正式資料資產完成盤點及分級
- [ ] 個資權利請求、匯出、保存與刪除流程通過
- [ ] 限制內容未出現在未授權搜尋、推薦、快取及公開 API
- [ ] 第三方服務資料傳輸符合核准用途

### 視覺與操作
- [ ] 全部管理頁面沿用 PDS 與 NAD 規範
- [ ] 深淺色、響應式、多語及 WCAG 2.2 AA 驗收
- [ ] 載入、失敗、離線、無權限及危險操作狀態完整
- [ ] 安全數據真實可追溯，不顯示虛構指標
- [ ] 作用相同的重複元件完成遷移及清理

### 基礎設施與效能
- [ ] 主機、容器、資料庫、S3 安全基線通過
- [ ] 安全掃描及日誌未造成重大效能退化
- [ ] 備份可用且完成隔離環境還原演練
- [ ] 告警、事件應變及稽核證據完整
- [ ] Android 完成實際安全測試，iOS 未驗證項目獨立列示

### 正式部署與複驗
- [ ] 所有工程相依項目及發布鎖已確認
- [ ] 全量安全回歸及資料完整性測試通過
- [ ] 正式發布產物及部署版本正確
- [ ] 正式環境安全設定、核心功能及監控複驗通過
- [ ] 回滾計畫、復原證據及剩餘風險紀錄完整

## 各節散列驗收閘門
- [ ] SDG01–08：完整資產清冊、資料流及風險對照，每個已知公開服務明確用途。
- [ ] 所有受保護 API 由伺服器執行物件／欄位權限；不得僅前台隱藏。
- [ ] 未設SMTP停信箱驗證、依賴驗證信箱的復原與權限流程須調整，不冒充驗證。
- [ ] 敏感操作不得樂觀更新；後端確認、影響預覽、再驗證、防重複提交、實際結果及稽核。
- [ ] 事件誤報、重複、等待、緩解、複驗失敗、風險例外均可追溯；例外不當修補完成。
- [ ] 未知、過期、失敗資料不能顯示安全通過；掃描須授權隔離，不在正式站任意做破壞測試。
- [ ] 既有內容授權與限制保留；不新增已取消的文化專屬治理。一般限制資料不得從搜尋、推薦、快取、API、媒體等越權洩漏。
- [ ] 保留期限屬初始建議，核對容量及適用法；刪除涵蓋索引、衍生資料、可控快取及物件；不可變備份還原後重套刪除。
- [ ] 所有九個效能指標實際量測，另外記錄 API p95、額外延遲、掃描資源占用及事件寫入成本；RPO/RTO需還原演練。
- [ ] 引用遷移、相容性、測試與回滾先行，禁止將不同責任的分層防護當重複功能。
- [ ] 全站設計與NAD、完整狀態、無障礙、效能、Android實測與iOS未驗證獨立記錄。
- [ ] W1/Z1備份獨立驗收、鎖與明確授權；L1維持正式營運，禁止自行重置或DNS切換；正式環境全量複驗才可判定完成。

## 逐項工程驗收
- [ ] SDG01 安全資產全量盤點：建立網域、主機、容器、API、資料庫、儲存及外部服務清冊；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。 驗收須具備完整資產清冊、資料流圖及風險對照，所有已發現的公開服務均有明確用途。
- [ ] SDG02 全站攻擊面盤點：清查公開端口、測試路由、管理入口、過期 API 及非必要服務；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。 驗收須具備完整資產清冊、資料流圖及風險對照，所有已發現的公開服務均有明確用途。
- [ ] SDG03 威脅模型：建立資料流、信任邊界、STRIDE 威脅模型與風險清冊；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。 驗收須具備完整資產清冊、資料流圖及風險對照，所有已發現的公開服務均有明確用途。
- [ ] SDG04 零信任架構：依身分、資源、用途及環境授權，不信任單純的內網來源；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。 驗收須具備完整資產清冊、資料流圖及風險對照，所有已發現的公開服務均有明確用途。
- [ ] SDG05 安全政策中心：集中管理政策版本、套用範圍、生效時間及回滾版本；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。 驗收須具備完整資產清冊、資料流圖及風險對照，所有已發現的公開服務均有明確用途。
- [ ] SDG06 安全風險分級：結合漏洞嚴重度、可利用性、對外暴露及資料敏感度；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。 驗收須具備完整資產清冊、資料流圖及風險對照，所有已發現的公開服務均有明確用途。
- [ ] SDG07 舊系統安全繼承：保留有效的 SSO、金鑰、稽核及安全政策，淘汰失效規則；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。 驗收須具備完整資產清冊、資料流圖及風險對照，所有已發現的公開服務均有明確用途。
- [ ] SDG08 安全責任矩陣：定義各模組政策擁有者、執行者、審查者及事故責任；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。 驗收須具備完整資產清冊、資料流圖及風險對照，所有已發現的公開服務均有明確用途。
- [ ] SDG09 統一 SSO 安全強化：繼承既有會員認證及 OIDC 架構，不另建 CMS 登入；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。 既有 SMTP 未設定時停用信箱驗證的規則保留，但必須同步調整依賴已驗證信箱的復原、通知及權限提升流程，不得將未驗證信箱視為已驗證。
- [ ] SDG10 多因素認證：管理員強制 MFA，支援 TOTP、備用碼及經核准的 Passkey 機制；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。 既有 SMTP 未設定時停用信箱驗證的規則保留，但必須同步調整依賴已驗證信箱的復原、通知及權限提升流程，不得將未驗證信箱視為已驗證。
- [ ] SDG11 統一權限政策：RBAC 角色管理結合必要的 ABAC 資源屬性限制；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。 既有 SMTP 未設定時停用信箱驗證的規則保留，但必須同步調整依賴已驗證信箱的復原、通知及權限提升流程，不得將未驗證信箱視為已驗證。
- [ ] SDG12 工作階段治理：裝置清單、Session 撤銷、Refresh Token 輪替、跨裝置登出；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。 既有 SMTP 未設定時停用信箱驗證的規則保留，但必須同步調整依賴已驗證信箱的復原、通知及權限提升流程，不得將未驗證信箱視為已驗證。
- [ ] SDG13 敏感操作再驗證：保留既定一小時敏感操作驗證期限，極高風險操作另行重新驗證；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。 既有 SMTP 未設定時停用信箱驗證的規則保留，但必須同步調整依賴已驗證信箱的復原、通知及權限提升流程，不得將未驗證信箱視為已驗證。
- [ ] SDG14 密碼與帳號保護：安全雜湊、外洩密碼檢查、登入限流、帳號枚舉防護；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。 既有 SMTP 未設定時停用信箱驗證的規則保留，但必須同步調整依賴已驗證信箱的復原、通知及權限提升流程，不得將未驗證信箱視為已驗證。
- [ ] SDG15 帳號復原安全：防止重設連結重複使用、驗證碼濫用及社交工程；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。 既有 SMTP 未設定時停用信箱驗證的規則保留，但必須同步調整依賴已驗證信箱的復原、通知及權限提升流程，不得將未驗證信箱視為已驗證。
- [ ] SDG16 特權與服務帳號：最小權限、用途區隔、短期憑證、緊急帳號與使用紀錄；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。 既有 SMTP 未設定時停用信箱驗證的規則保留，但必須同步調整依賴已驗證信箱的復原、通知及權限提升流程，不得將未驗證信箱視為已驗證。
- [ ] SDG17 統一 API 防護層：Schema 驗證、內容型別、請求大小限制與統一錯誤格式；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。 所有授權均以伺服器端為最終判定，禁止只透過前台隱藏按鈕達成權限控制。
- [ ] SDG18 物件與欄位層級授權：防止跨會員讀取、IDOR／BOLA、越權修改及過度資料回傳；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。 所有授權均以伺服器端為最終判定，禁止只透過前台隱藏按鈕達成權限控制。
- [ ] SDG19 注入漏洞防護：參數化查詢、輸入驗證、輸出編碼與安全 HTML 清理；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。 所有授權均以伺服器端為最終判定，禁止只透過前台隱藏按鈕達成權限控制。
- [ ] SDG20 瀏覽器安全政策：CSP、HSTS、CSRF、CORS、Cookie、Referrer Policy 等治理；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。 所有授權均以伺服器端為最終判定，禁止只透過前台隱藏按鈕達成權限控制。
- [ ] SDG21 上傳與附件防護：真實檔案格式辨識、大小限制、惡意檔案掃描、隔離區；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。 所有授權均以伺服器端為最終判定，禁止只透過前台隱藏按鈕達成權限控制。
- [ ] SDG22 外部請求安全：SSRF 防護、允許來源、重新導向驗證及外連限制；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。 所有授權均以伺服器端為最終判定，禁止只透過前台隱藏按鈕達成權限控制。
- [ ] SDG23 API 濫用防護：依端點、帳號及風險設定限流、資源預算、防重放與冪等性；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。 所有授權均以伺服器端為最終判定，禁止只透過前台隱藏按鈕達成權限控制。
- [ ] SDG24 即時通訊與 Webhook 安全：SSE、WebSocket 授權及撤銷、Webhook 簽章驗證與去重；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。 所有授權均以伺服器端為最終判定，禁止只透過前台隱藏按鈕達成權限控制。
- [ ] SDG25 Cloudflare 安全整合：充分利用現有方案可用的 TLS、WAF、DDoS、DNS 及流量防護能力；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。 本工程與基礎設施全面升級工程共用部署基線，Cloudflare 以免費資源優先，不自行升級付費方案。
- [ ] SDG26 來源站保護：避免公開服務直接繞過已設定的邊緣防護；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。 本工程與基礎設施全面升級工程共用部署基線，Cloudflare 以免費資源優先，不自行升級付費方案。
- [ ] SDG27 VPS 安全基線：作業系統安全更新、SSH 金鑰、主機防火牆、最小權限；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。 本工程與基礎設施全面升級工程共用部署基線，Cloudflare 以免費資源優先，不自行升級付費方案。
- [ ] SDG28 服務網路隔離：區隔 Web、資料庫、物件儲存、監控、開發及模擬器網路；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。 本工程與基礎設施全面升級工程共用部署基線，Cloudflare 以免費資源優先，不自行升級付費方案。
- [ ] SDG29 Docker 容器安全：非 root 執行、限制 capabilities、資源限制、唯讀檔案系統等；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。 本工程與基礎設施全面升級工程共用部署基線，Cloudflare 以免費資源優先，不自行升級付費方案。
- [ ] SDG30 憑證與加密傳輸：TLS 憑證自動續期、到期告警、內部敏感通訊加密；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。 本工程與基礎設施全面升級工程共用部署基線，Cloudflare 以免費資源優先，不自行升級付費方案。
- [ ] SDG31 金鑰與 Secret 管理：集中管理、用途隔離、輪替、撤銷及避免寫入程式碼；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。 本工程與基礎設施全面升級工程共用部署基線，Cloudflare 以免費資源優先，不自行升級付費方案。
- [ ] SDG32 正式環境隔離：正式、開發、測試及備份環境分離，禁止測試憑證進入正式站；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。 本工程與基礎設施全面升級工程共用部署基線，Cloudflare 以免費資源優先，不自行升級付費方案。
- [ ] SDG33 資料資產目錄：登錄資料來源、擁有者、用途、存放位置與責任人；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。 隱私同意不能只是一個全站通用布林值，須依處理目的及適用依據管理。
- [ ] SDG34 資料分級引擎：全模組支援 L0–L3 分級及預設保護規則；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。 隱私同意不能只是一個全站通用布林值，須依處理目的及適用依據管理。
- [ ] SDG35 統一資料字典：欄位定義、格式、關聯、敏感度、是否允許公開；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。 隱私同意不能只是一個全站通用布林值，須依處理目的及適用依據管理。
- [ ] SDG36 資料血緣追蹤：追蹤匯入、轉換、發布、搜尋索引及外部輸出；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。 隱私同意不能只是一個全站通用布林值，須依處理目的及適用依據管理。
- [ ] SDG37 個資最小化：移除非必要蒐集欄位，檢查公開檔案及個資暴露；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。 隱私同意不能只是一個全站通用布林值，須依處理目的及適用依據管理。
- [ ] SDG38 同意與告知管理：保存同意版本、用途、時間、撤回及政策異動；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。 隱私同意不能只是一個全站通用布林值，須依處理目的及適用依據管理。
- [ ] SDG39 個資權利請求：查詢、閱覽、製給複製本、更正、停止利用及刪除等申請流程；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。 隱私同意不能只是一個全站通用布林值，須依處理目的及適用依據管理。
- [ ] SDG40 隱私影響評估：針對推薦演算法、私人訊息、錄音、第三方服務與新功能評估；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。 隱私同意不能只是一個全站通用布林值，須依處理目的及適用依據管理。
- [ ] SDG49 資料庫安全：資料庫角色分權、網路隔離、敏感查詢及存取稽核；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。
- [ ] SDG50 資料加密：依敏感度採用儲存加密、欄位加密及獨立金鑰管理；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。
- [ ] SDG51 S3 物件儲存安全：私有 Bucket、限時簽章網址、物件權限、版本控制；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。
- [ ] SDG52 測試資料去識別化：禁止直接複製完整正式會員資料至開發與模擬器；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。
- [ ] SDG53 資料保存政策：依資料種類與用途設定保存期限、到期及例外；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。
- [ ] SDG54 全域刪除與復原：區分軟刪除、永久刪除、依法保留及跨儲存清理；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。
- [ ] SDG55 備份安全：備份加密、獨立憑證、完整性驗證及跨故障域副本；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。
- [ ] SDG56 災難復原：PostgreSQL 時點復原、S3 還原及完整應用服務演練；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。
- [ ] SDG57 統一安全日誌：整合 Web、API、認證、資料庫、主機及容器安全事件；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。
- [ ] SDG58 安全稽核鏈：保存操作者、資源、操作、時間、結果、政策版本及追蹤 ID；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。
- [ ] SDG59 異常行為偵測：登入異常、權限提升、大量匯出及非預期資料存取；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。
- [ ] SDG60 告警治理：事件分級、去重、聚合、抑制重複告警及升級通知；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。
- [ ] SDG61 統一事故管理：事件建立、分派、調查、隔離、修復、複驗及結案；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。
- [ ] SDG62 事件證據保存：限權保存原始證據、雜湊驗證與證據存取紀錄；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。
- [ ] SDG63 安全應變手冊：帳號遭入侵、金鑰外洩、惡意流量、資料外洩等處置程序；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。
- [ ] SDG64 外洩通知與事後檢討：依適用法律、事件性質及核准程序通報、通知及分析根因；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。
- [ ] SDG65 原始碼安全掃描：導入 SAST、危險程式模式檢查及安全規則；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。 掃描工具可優先評估 Trivy、Gitleaks、Semgrep、OWASP ZAP 等，但先核對既有工具，避免安裝多套作用完全相同的掃描服務。動態安全測試須在經授權的隔離環境執行，正式站不得任意進行破壞性測試。
- [ ] SDG66 相依套件漏洞治理：SCA、Lockfile 管理、CVE 追蹤及可利用性分析；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。 掃描工具可優先評估 Trivy、Gitleaks、Semgrep、OWASP ZAP 等，但先核對既有工具，避免安裝多套作用完全相同的掃描服務。動態安全測試須在經授權的隔離環境執行，正式站不得任意進行破壞性測試。
- [ ] SDG67 容器映像掃描：基礎映像、系統套件及應用程式相依性掃描；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。 掃描工具可優先評估 Trivy、Gitleaks、Semgrep、OWASP ZAP 等，但先核對既有工具，避免安裝多套作用完全相同的掃描服務。動態安全測試須在經授權的隔離環境執行，正式站不得任意進行破壞性測試。
- [ ] SDG68 Secret 掃描：檢查 Git 歷史、提交內容、建置產物及日誌；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。 掃描工具可優先評估 Trivy、Gitleaks、Semgrep、OWASP ZAP 等，但先核對既有工具，避免安裝多套作用完全相同的掃描服務。動態安全測試須在經授權的隔離環境執行，正式站不得任意進行破壞性測試。
- [ ] SDG69 SBOM 管理：每個正式版本產生軟體物料清單；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。 掃描工具可優先評估 Trivy、Gitleaks、Semgrep、OWASP ZAP 等，但先核對既有工具，避免安裝多套作用完全相同的掃描服務。動態安全測試須在經授權的隔離環境執行，正式站不得任意進行破壞性測試。
- [ ] SDG70 GitHub 安全治理：保護主要分支、限制 Actions 權限、審查及必要測試；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。 掃描工具可優先評估 Trivy、Gitleaks、Semgrep、OWASP ZAP 等，但先核對既有工具，避免安裝多套作用完全相同的掃描服務。動態安全測試須在經授權的隔離環境執行，正式站不得任意進行破壞性測試。
- [ ] SDG71 第三方服務治理：SMTP、AI Gateway、翻譯、圖片、監控等供應商資料用途及權限；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。 掃描工具可優先評估 Trivy、Gitleaks、Semgrep、OWASP ZAP 等，但先核對既有工具，避免安裝多套作用完全相同的掃描服務。動態安全測試須在經授權的隔離環境執行，正式站不得任意進行破壞性測試。
- [ ] SDG72 正式產物安全：簽章、校驗值、版本追蹤、建置來源及正式部署產物驗證；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。 掃描工具可優先評估 Trivy、Gitleaks、Semgrep、OWASP ZAP 等，但先核對既有工具，避免安裝多套作用完全相同的掃描服務。動態安全測試須在經授權的隔離環境執行，正式站不得任意進行破壞性測試。
- [ ] SDG73 安全儀表板重構：資料密度適當、重要風險優先、統一指標定義；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。
- [ ] SDG74 安全事件工作區：主從式布局、複合篩選、詳情抽屜及快速定位；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。
- [ ] SDG75 權限矩陣視覺化：角色與資源交叉表、有效權限與繼承來源；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。
- [ ] SDG76 安全政策編輯器：表單分組、差異比較、影響範圍預覽及生效管理；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。
- [ ] SDG77 即時安全動效：事件增量更新、掃描進度、局部狀態更新；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。
- [ ] SDG78 危險操作流程：影響預覽、再驗證、確認、執行、結果及稽核；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。
- [ ] SDG79 前台隱私與帳號安全中心：登入裝置、隱私偏好、資料請求、安全通知；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。
- [ ] SDG80 跨裝置及無障礙：深淺色、多語、鍵盤、螢幕閱讀器及降低動效；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。
- [ ] SDG81 統一認證中介層：移除各模組重複的 Token、Session 與身分解析程式；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。
- [ ] SDG82 統一授權政策執行：共用權限判定契約，保留資源層級的必要檢查；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。
- [ ] SDG83 統一安全事件模型：整合重複日誌、告警與稽核資料來源；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。
- [ ] SDG84 統一資料治理任務：整合匯出、保存到期、刪除與去識別化背景作業；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。
- [ ] SDG85 安全查詢效能：權限查詢索引、適當快取及精確撤銷機制；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。
- [ ] SDG86 安全掃描資源控制：限制掃描併發、CPU、RAM、I/O 及執行時段；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。
- [ ] SDG87 日誌與監控儲存優化：分區、壓縮、輪替、保存期限與磁碟容量保護；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。
- [ ] SDG88 前端安全介面效能：分頁、虛擬化、圖表延遲載入、增量更新及取消無效請求；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。
- [ ] SDG89 全角色授權測試：訪客、會員、編輯、審查、管理及服務帳號正負向測試；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。 依各階段相依性執行。
- [ ] SDG90 全站安全回歸：依 ASVS、API 安全及既有需求建立驗收矩陣；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。 依各階段相依性執行。
- [ ] SDG91 原生 App 資安驗收：安全儲存、登入、連線、深層連結、快取及隱私；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。 依各階段相依性執行。
- [ ] SDG92 資料治理完整性測試：分級、授權、匯出、刪除、搜尋及跨模組資料一致性；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。 依各階段相依性執行。
- [ ] SDG93 備份與復原驗收：實際還原、完整性、復原時間及復原點測試；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。 依各階段相依性執行。
- [ ] SDG94 負載與故障演練：安全防護成本、服務降級、連線中斷及告警失敗測試；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。 依各階段相依性執行。
- [ ] SDG95 安全遷移與正式部署：隔離施工、部署鎖、資料遷移驗證及回滾；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。 依各階段相依性執行。
- [ ] SDG96 正式站全量複驗：核對版本、安全設定、真實功能、監控及剩餘風險；依完整 PLAN.md、ACCEPTANCE.md、acceptance.json、適用附件及實際測試證據驗收。 依各階段相依性執行。

全量正式產品，正式部署與正式環境複驗。禁止 MVP、展示版、假安全介面、部分通過視為完成。