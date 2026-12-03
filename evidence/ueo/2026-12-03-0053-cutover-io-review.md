# 2026-12-03 00:53｜12/9 共用 S3 切換、獨立還原分流及 I/O 評估

使用者要求 12/9 切換而音檔還原繼續完成，閒置 VPS 同時多線施工，並明確要求可變通自訂規則。以本契約區分上線、獨立副本、最終結案：新平台候選直接沿用原 S3，額外未完成公開音檔副本不再一律阻塞應用切換評估；保留 4350/49535、餘45185 的真實風險與未驗狀態，不虛構備份。若到 12/8 仍未完成，以實際資料來源、回滾、完整產品、寫入與安全、必要資料獨立復原、精確殘餘風險核對，向使用者取得該特定例外的 go/no-go，才可考慮正式切換。不是現在授權 DNS，不作全面免除資料保全。S3 與 L1 保留，獨立副本持續至全量。

00:48 實查 W1/Z1 各8核、47040MiB，可用45968/46292MiB、負載0.01/0.00。各最多2個獨立受限工作，初始2核/8192MiB每工作、每台合計4核/16GiB，總控5個就緒job、第6個有資源互斥實證才允許。不等於已啟動或壓測通過。原單一控制、共享寫入、實際資源鎖、不繞過拒絕維持。

00:52 S3 Ubuntu24.04.5/6.8.0-151，2核、7941MiB RAM、可用7069MiB、swap0B，QEMU虛擬4T磁碟rotational=1（不證明供應商底層實體媒體類型），mq-deadline、可選none、read-ahead128KiB、nr_requests256，已有明確dirty_background_bytes32MiB/dirty_bytes128MiB、swappiness40，音檔LRU24MiB。該時刻CPU PSI some avg10 17.49、memory/io avg10 0；不能僅由一個iowait尖峰判斷瓶頸。Ubuntu apt metadata有tuned 2.21.0-1ubuntu2、systemd-zram-generator 1.1.2-3，皆未安裝。優先有界實測與可回滾TuneD最小自訂調校；不直接套整套profile；zram暫緩。既有資料保全繼續，未安裝套件、未改線上來源參數、未新增還原收據、未正式開工或切換。參考上游 https://github.com/redhat-performance/tuned 及 https://github.com/systemd/zram-generator ，Linux PSI https://docs.kernel.org/accounting/psi.html 。
