# 手機 Codex Cloud 使用指引

建議環境名稱：Pinuyumayan UEO — Engineering Center
GitHub repository：fj5200-ui/pinuyumayan-engineering-center
起始分支：main（每個任務獨立分支）
初始用途：公開工程管理庫的合成測試及契約程式，不包含網站私有原始碼。
語言／工具：Python 3.10+、Git；以標準庫為主。初始不加入VPS連線、正式密鑰、外部API付費帳戶、私人資料或額外服務憑證；任務網路保持最小必要存取。
建議環境驗證命令：`python3 codex/validate_handoff.py --root .`

## 一次性設定
在ChatGPT網頁版或桌面版的Codex Cloud建立並發布環境。使用自己的GitHub連線選擇上述repository，確認具備建立工作分支/PR的權限；執行唯讀驗證後再發布環境。手機可選擇已發布的環境執行新任務。實際環境建立/發布仍須由使用者在Codex介面完成；本庫設定不會自動建立OpenAI雲端環境。
官方說明：https://help.openai.com/zh-hant/articles/20001545-using-codex-cloud
技術設定：https://learn.chatgpt.com/docs/environments/cloud-environments

## 手機派工
先選已發布環境、最新main為基準，在三個分開的Codex Cloud任務中各輸入一個包：
- CX-G00-001：唯讀派工就緒判定器
- CX-G00-002：驗收證據校驗器
- CX-G00-003：跨工程契約責任映射

通用指令：
「讀取AGENTS.md、codex/CONTRACT.md、codex/QUEUE.json與最新總控規格。只執行CX-G00-001（替換為本次指定ID）。在自己的隔離分支內完成實作及實際測試，只寫本包允許的路徑，交付去敏收據與PR，不合併main、不部署、不修改總控與原驗收狀態。」

完成後檢查Codex的真實diff、測試及PR，將PR連結交給UEO對照原規格、證據和資源鎖。不同CX包使用不同任務和分支，不在同一環境的同一工作分支並行覆蓋。重要成果提交Git，不依賴未提交雲端工作區長期保留。

## 私有應用來源
目前GitHub管理庫不含正式網站程式碼，不能直接進行真實前端、API或現有還原程式修改。待使用者另核准私有程式碼來源與最小權限環境，再建立第二個Codex Cloud環境。不要把網站源碼、憑證、備份或個資放入本公開庫。
