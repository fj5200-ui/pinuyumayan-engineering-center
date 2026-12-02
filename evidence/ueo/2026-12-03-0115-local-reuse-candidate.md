# 2026-12-03 01:15｜總控立即執行：音檔獨立副本重用工具

既有唯一總控 run_now 回傳inline執行，取得真實總控fence40及A線fence10。W1獨立工作區新實作可重複執行本機SHA256與長度匹配副本工具，預設plan-only，apply需清冊與收據精確pin及既有local lock，原子不覆寫、完整讀回及durable receipt，不使用來源網路。W1 systemd scope 2vCPU/8GiB、非root合成暫存fixture，實測15/15通過，程式及測試SHA256與候選收據一致。已提交draft PR #7，head 8b299af969b0fa023124be0516b1d87cc7a83bc0，兩原始檔Git blob已核對。候選尚未獨立審查或實際部署；未增加正式音檔還原，仍4405/49535、餘45130。需獨立查核中斷reconciliation、WAL及路徑安全後才考慮套用。不是完整INF-R63/65/68驗收、不證明S3來源負載改善。zram排除、TuneD尚未安裝、正式G00及既有隔離G01範圍維持。未啟動第二總控。
