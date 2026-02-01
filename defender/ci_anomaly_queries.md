# CI Anomaly Queries

These logic patterns (expressed as generic SQL/Pseudo-code) are designed to detect the covert channels demonstrated in this repository.

## 1. Artifact Channel Detection

**Heuristic:** Build artifacts should have predictable names and reasonable counts. Exfiltration often generates many small artifacts or artifacts with high-entropy names.

### Query 1: High Artifact Count
```sql
SELECT
  workflow_run_id,
  COUNT(*) as artifact_count
FROM ci_artifacts
GROUP BY workflow_run_id
HAVING artifact_count > 10
```
*Rationale:* Most builds produce 1-3 artifacts (binary, logs, coverage). 10+ is suspicious (chunked exfil).

### Query 2: Suspicious Naming Pattern
```sql
SELECT
  artifact_name,
  workflow_run_id
FROM ci_artifacts
WHERE 
  -- Hex string of 32 chars or more
  artifact_name REGEXP '[a-fA-F0-9]{32,}' 
  OR
  -- "Exfil" or "Chunk" keywords
  artifact_name LIKE '%exfil%'
```

## 2. Cache Channel Detection

**Heuristic:** The cache channel relies on "Oracle" probing—writing many unique keys to standard storage.

### Query 3: High Cache Write Velocity
```sql
SELECT
  repository,
  actor,
  COUNT(*) as cache_saves_1h
FROM ci_cache_events
WHERE 
  event_type = 'save'
  AND timestamp > NOW() - INTERVAL 1 HOUR
GROUP BY repository, actor
HAVING cache_saves_1h > 20
```
*Rationale:* A standard build run saves 1-2 caches (npm, pip). Saving 20+ keys in an hour implies data encoding.

### Query 4: Small Cache Anomalies
```sql
SELECT
  cache_key,
  size_bytes
FROM ci_cache_metadata
WHERE 
  -- Encryption/Exfil payloads are often small but numerous
  size_bytes < 1024 
  AND event_type = 'save'
ORDER BY timestamp DESC
```

## 3. Timing Channel Detection

**Heuristic:** Timing steps should be consistent. A step that oscillates strictly between 1s and 6s is a digital signal.

### Query 5: Step Duration Bimodality
```sql
SELECT 
  step_name,
  STDDEV(duration_seconds) as variance
FROM workflow_step_logs
WHERE step_name = 'Calculate and Sleep' -- or generic 'run'
GROUP BY step_name
HAVING variance > 2.0
```
*Rationale:* If a step usually takes 10s, it might range 9-11s. If it oscillates 1s vs 6s, the variance is distinct and artificial.

## 4. Persistence Detection

### Query 6: The Ouroboros (Self-Triggering)
```sql
SELECT 
  t1.workflow_id as parent,
  t2.workflow_id as child
FROM workflow_events t1
JOIN workflow_events t2 ON t1.run_id = t2.parent_run_id
WHERE 
  t1.workflow_id = t2.workflow_id
  AND t2.trigger_type = 'workflow_run'
```
*Rationale:* A workflow that triggers *itself* (or a copy of itself) upon completion is a signature persistence loop.
