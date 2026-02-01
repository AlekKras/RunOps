# Defenses & Mitigations

Defenses must be mapped to the specific channel mechanics.

## 1. Artifact Channel Defense

### Policy Control
-   **Naming Convention:** Enforce a policy that artifact names must match `^build-logs-[a-z0-9]+$` or similar. Block high-entropy or hex-only names.
-   **Retention:** Set artifact TTL to 1 day or less to minimize the window for exfiltration recovery.

### Monitoring
-   **Anomaly Queries:** Alert on workflows uploading > 10 artifacts per run.
-   **Entropy Scanning:** (As demonstrated by `entropy_guard.py`) Scan artifact contents for high Shannon entropy (indicative of encrypted/compressed payloads).

## 2. Cache Channel Defense

### Policy Control
-   **Cache Scoping:** Strictly enforce branch-scoped caches. Do not allow PRs to access `main` branch caches (GitHub default, but check restrictions).
-   **Write Permissions:** Remove `write` permission for `actions` if the workflow does not legitimately need to save caches.

### Monitoring
-   **High Churn:** Alert on repositories generating > 50 new cache keys per hour.
-   **Key Pattern:** Look for cache keys with high entropy or incremental indices (`key-0`, `key-1`).

## 3. Timing Channel Defense

### Policy Control
-   **Timeouts:** Set strict `timeout-minutes` on all steps and jobs.
-   **Code Review:** Grep for `sleep`, `Wait-Event`, or long calculation loops in workflow PRs.

### Monitoring
-   ** Deviation Analysis:** Baseline the average duration of steps. Alert if a step's duration variance exceeds 300% (Short vs Long).

## 4. Persistence Defense

### Policy Control
-   **Restrict Triggers:** Disable `workflow_run` triggers for unverified workflows.
-   **Approval:** Require approval for all workflows running on `schedule`.

### Monitoring
-   **Loop Detection:** Detect workflows that trigger each other in a closed loop (A triggers B triggers A).
