# 2026-12-02 20:50｜私有應用源碼匯入前置

使用者已建立私有應用原始碼庫；實際 GitHub 查驗為 private、空庫、main，已連線帳戶具推送權限。管理庫依舊公開且不接收應用源碼、私密路徑、憑證或正式資料。此次只做獨立來源準備，不改L1、正式服務、DNS或原工程派發範圍。

- 選定已驗證正式來源 7800c285f16c8de4633de32360ceb9b84ac5f5cf 為初始基線（Web已知對應版本的原碼差異已另行核對）。較新的未驗證HEAD及W1維護r2候選不混入初始基線，不覆蓋或遺失原來源。
- 保留原已校驗的Web/CMS/API及packages來源封包。首次較大補充傳輸HTTP錯誤且確認未送達；採已存在原封包與必要原生/建置補充封包進行有界傳輸，補充7600163 bytes，SHA256 9d5aba172f313270d38d8c3545af7b1f8095763590b2c792c149d60b8046b761，實際送達校驗一致。L1只讀Git封存，沒有寫入。
- 隔離審查3138檔、56351144 bytes；來源封包安全路徑與regular files檢查通過。排除5個歷史驗收/日誌檔；靜態常見憑證特徵、完整私鑰區塊及敏感literal/URL查核，初始候選保守保留已核對應用源碼、測試fixture、共用/原生源碼與必要開發建置檔，未發現待處置的候選高疑慮literal/URL；1個環境範例連線值清空。沒有讀取或輸出正式secret values。靜態篩查不代表保證無任何秘密，仍需適用獨立安全審查。
- 實際建立W1本機獨立Git提交 f350e78cf3db79722671c7995cf33439d52f032b、tree 730aaef5e4b1924542459f7361707a756bc8c3a0。2754個tracked files、約53.77MB；Web1177、CMS518、API616、Android263、iOS80、packages64、design-system3、必要infra11/scripts9、根設定與新README/AGENTS/來源範圍清冊。388個未選入檔案（包括正式運維腳本/配置與舊入口文件）保留於隔離原來源供後續核對。無GitHub Actions workflow、真實會員資料、正式環境檔、簽章金鑰或開發cache。iOS僅保留原來源供共用native token契約，建置/實機仍暫緩。
- Git fsck通過；2754個tracked files與範圍清冊一致，逐檔對照manifest內2753個檔案雜湊與大小（manifest自身不自我雜湊），工作樹clean。Node v24.22.1必要根腳本語法檢查與外部影音、PDS native tokens、文化分類、影音分類四組原契約 --check 皆實際pass。未執行完整應用build、全量測試、Android/iOS實機、正式部署及驗收。
- W1無已設定的Git credential helper或gh session。為授權單一私有庫初次批量Git推送，在隔離位置生成專用Ed25519匯入keypair，私鑰權限0600、未顯示/上傳，GitHub官方ED25519 host fingerprint已核對。僅需使用者在該私有庫核准repo-scoped write deploy key，實際推送前仍須確認庫private、空庫、目前HEAD及host身份，匯入完成後撤銷專用key。不給予帳號級權限、不用PAT或正式密鑰。公開證據不含公/私鑰內容。
- 實際狀態 LOCAL_CURATED_IMPORT_PREPARED / GITHUB_SOURCE_NOT_PUSHED / USER_REPO_SCOPED_IMPORT_AUTH_REQUIRED。新私有庫已建立但仍空白；Codex私有應用環境尚未綁定、未派發私有工項，不計原工程完成。管理庫Codex與原A–E合法施工不因這項新增來源工作全局阻塞。既有工具安全拒絕不重試或繞過。
