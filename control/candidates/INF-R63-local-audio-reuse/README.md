# Local audio reuse candidate

INF-R63/65/68 isolated candidate. Reuses exact SHA-256 and length-matching independent local copies only. Default plan-only; explicit apply requires the current manifest and receipt pins, existing local lock and authorized coordinator. No network access. Writes distinct verified files and durable per-object receipts. Do not deploy until independently reviewed. Run `python3 -B -m unittest -v test_local_reuse` in an isolated workspace. Existing source protection and incomplete full restore remain open.
