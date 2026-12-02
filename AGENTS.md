# SONAPSE-NEXUS Agent & Scientific Integrity Rules

1. **Upstream Read-Only Boundary:** Never modify `C:/Users/kai99/Desktop/kjk`, `SONAPSE-central`, `SUPERMIX-central`, or `nexus.db`. Always open `nexus.db` with SQLite URI `mode=ro`.
2. **Surface Pro Resource Guardrails:** Enforce `minimum_free_disk_gb >= 15.0`, `max_concurrent_experiments = 1`, `cpu_threads <= 4`, and respect `PAUSE_REQUESTED` in upstream control directories.
3. **Sealed Evaluation Isolation:** Never read `SUPERMIX-central/research/campaign_iv/supermix_eval_sets/level_*.jsonl` or `sealed_test_split` from training, replay, diagnostics, governor, or transaction validation code paths.
4. **Honest Empirical Reporting:** Preserve `None`/`null` for unavailable historical measurements, report negative and null findings prominently, never fabricate citations or numbers, and distinguish exploratory pilots from multi-seed paired confirmations.
5. **CLI Naming:** Always expose `nexus-agent` (never `nexus`, which belongs to `nexus_research`).
