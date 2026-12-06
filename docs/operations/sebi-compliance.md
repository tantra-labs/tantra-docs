# SEBI & Indian Broker Compliance Checklist

> **Mandatory Legal/Circular Verification.** Regulatory thresholds and exchange circulars change periodically. Verify every numeric limit (orders-per-second thresholds, OTR limits, freeze quantities, audit retention period, static IP rules) against current SEBI circulars and NSE/BSE/broker notices before enabling live order routing.

## 1. Pre-Live Verification Checklist

| Control | Tantra Mechanism | Operator Action Before Going Live |
|---|---|---|
| **Static Egress IP** | `AdapterConfig.source_address` / `proxy_url` (`tantra-adapters`); `tantra-exec` HTTP client | Provision a dedicated static IPv4 egress address, register it on the broker developer portal per API key, and verify outbound source IP from the runtime host (`curl -s ifconfig.me`). |
| **Exchange Algo ID Tagging** | `RiskEngine` algo registry (`algo_id`); `encode_order_tag` (`tantra-exec` / `tantra-adapters`) | Register every live strategy's `algo_id` with your broker/exchange as required, bind the exact `algo_id` in strategy configuration, and confirm non-empty tags in paper logs. |
| **Pre-Trade Risk Gate** | `tantra-risk` (`RiskEngine`) | Confirm price collars, maximum order quantity/notional, reduce-only checks, daily loss limits, and kill-switch thresholds are configured and enabled. Never bypass `RiskEngine` in live mode. |
| **Orders-Per-Second (OPS) & OTR** | `tantra-risk` OTR circuit breaker; `tantra-exec` & `RateLimiterRegistry` token buckets | Configure per-key `orders` and `data` rate limits below your broker/exchange cap. Run **at most one** live execution process per API key so token buckets cannot be exceeded across replicas. |
| **Single-Session Discipline** | `SESSION_POLICIES` (`tantra-adapters`); `tantra-exec-auth` | Do not share one API key between interactive research scripts and live trading — re-authentication on a second process invalidates the live trading token (e.g., Zerodha 06:00 IST, Upstox 03:30 IST). |
| **Live Execution Opt-In** | `TANTRA_ALLOW_LIVE_PYTHON_ORDERS=1` (Python); `ExecGateway` mode (Rust) | Keep live execution disabled (`paper = true`) in staging/research environments. Only enable live flags on the hardened production host. |
| **Tamper-Evident Audit Trail** | `tantra-exec-audit` fsynced hash-chained WAL | Back up daily WAL segments to immutable (WORM / Object Lock) storage and verify hash chain integrity after backup and restore. Retain records for the full duration mandated by current SEBI circulars (typically 5+ years). |

## 2. Daily Pre-Market Readiness Routine (08:30–09:15 IST)

1. Confirm host time sync (`chronyc tracking` / NTP synchronized to IST/UTC).
2. Confirm `/api/v2/health` returns `200 OK` and verify disk space on `--journals-dir`, database, and audit WAL volumes.
3. Refresh daily broker OAuth/TOTP session tokens cleanly (for daily-expiring brokers such as Zerodha and Upstox) and check permissions (`0600`) on secret files.
4. Reconcile previous-day closing positions (`GET /api/v2/portfolio/positions`) against the broker back-office before 09:08 IST pre-open.
5. Verify kill-switch readiness (`POST /api/v2/portfolio/positions/close` emergency close path reachable by authorized `trade` token).
