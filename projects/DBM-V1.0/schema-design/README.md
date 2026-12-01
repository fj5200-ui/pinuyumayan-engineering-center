# Schema 領域設計（初始建議）
## 四、新一代資料庫領域劃分
建議採用單一 PostgreSQL 主要資料庫，透過 Schema 及領域服務管理不同業務，不在目前的 VPS 資源條件下過度拆分微服務與實體資料庫。
| Schema 建議名稱 | 管理範圍 |
|---|---|
| core | 全站基礎配置 |
| identity | 會員、認證、SSO、權限 |
| content | 共用內容、分類、標籤、關聯 |
| culture | 文化探索 |
| tribe | 部落及地理空間 |
| archive | 影音典藏 |
| language | 族語學習 |
| event | 活動消息 |
| news | 最新消息 |
| social | 社群系統 |
| messaging | 私人訊息 |
| notification | 通知及推播 |
| media | 媒體資產 |
| personalization | 偏好與推薦 |
| search | 搜尋索引與檢索配置 |
| cms | 後台配置及內容工作流程 |
| integration | 外部服務及介接配置 |
| support | 聯絡、回饋與服務支援 |
| audit | 操作稽核 |
| system | 系統狀態及維運資料 |
| migration | 遷移批次、映射及驗收紀錄 |
上述為邏輯領域規劃，不代表必須建立 21 個獨立資料庫。正式 Schema 須在既有資料結構盤點後定案。

正式契約待 DBM09–32、其他領域及第20項架構協同核定。