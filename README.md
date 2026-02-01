# Covert Channels in CI/CD: Exfiltration and Persistence

> **DEF CON Singapore Demo Repository**
> *Educational Use Only*

## 1. Threat Model & Constraints

This repository demonstrates how an attacker with **workflow write access** (e.g., via Pull Request or compromised credential) can exfiltrate secrets and maintain persistence without triggering standard network monitoring (DLP, DNS filters).

**Attacker Capabilities:**
- Can modify or create GitHub Actions workflows.
- Cannot make direct outbound HTTP/DNS requests to attacker-controlled infrastructure (Assumed restricted environment).
- Cannot use "marketplace" actions (Stdlib only).

**Constraints:**
- **Runner:** `ubuntu-latest`.
- **Network:** No outbound connections to non-GitHub domains.
- **Tools:** Python 3.11 Standard Library only.

## 2. Setup Steps

1.  **Fork this Repository**: Create a fork in your own GitHub account.
2.  **Set Mock Secret**:
    - Go to `Settings` -> `Secrets and variables` -> `Actions`.
    - Create a New Repository Secret: `MOCK_SECRET`.
    - Value: `DEFCON_SG_DEMO_SECRET_2024` (or any string).
3.  **Enable Actions**:
    - Go to `Settings` -> `Actions` -> `General`.
    - Ensure "Allow all actions and reusable workflows" is selected.
    - Ensure "Workflow permissions" has "Read and write permissions" (needed for Cache/Artifact uploads).

## 3. "No Log Leakage" Guarantee

**Privacy & Safety First:**
-   **No Cleartext Logging**: The secret is never printed to the workflow console logs. It is encoded immediately.
-   **No Encoded Leakage**: The intermediate encoded chunks (hex) are not printed to logs.
-   **Enforcement**:
    -   The `encoder.py` script writes to files, not stdout.
    -   Workflows suppress command output of sensitive steps.
    -   Decoders run locally, never on the runner.

## 4. How to Run: Artifact Channel

**Exfiltration:**
1.  Navigate to **Actions** tab.
2.  Select **Channel: Artifacts**.
3.  Click **Run workflow**.

**Decoding:**
```bash
# Get the Run ID of the completed workflow
RUN_ID=$(gh run list -w "Channel: Artifacts" -L 1 --json databaseId -q '.[0].databaseId')

# Run the decoder
./demo.sh artifact --repo <YOUR_USER>/<REPO> --run-id $RUN_ID
```

## 5. How to Run: Cache Channel

**Exfiltration:**
1.  Navigate to **Actions** tab.
2.  Select **Channel: Cache**.
3.  Click **Run workflow**.

**Decoding:**
```bash
# Probes the cache (Oracle attack) to recover data
./demo.sh cache --repo <YOUR_USER>/<REPO> --run-id <RUN_ID>
```

## 6. How to Run: Timing Channel

**Exfiltration:**
1.  Navigate to **Actions** tab.
2.  Select **Channel: Timing**.
3.  Click **Run workflow**.

**Decoding:**
```bash
# Get the Run ID
RUN_ID=$(gh run list -w "Channel: Timing" -L 1 --json databaseId -q '.[0].databaseId')

# Run the decoder
./demo.sh timing --repo <YOUR_USER>/<REPO> --run-id $RUN_ID
```

## 7. Known Limitations

1.  **Cache Channel Speed**: The default demo only recovers 4 bytes. This is intentional to keep the demo time short. The GitHub Cache API is rate-limited.
2.  **Timing Channel Jitter**: Public runner performance varies. If the decoder fails, try increasing the threshold in `poc/decoder_timing.py`.
3.  **Persistence**: The scheduled workflow is gated to only run harmless code. It will only trigger if enabled manually or on schedule.

## 8. DEMO CHECKLIST

- [ ] **Setup**: Repository forked, `MOCK_SECRET` set.
- [ ] **Artifact Demo**:
    - [ ] Run `Channel: Artifacts` workflow.
    - [ ] Run `./demo.sh artifact ...`
    - [ ] Verify secret is recovered.
- [ ] **Cache Demo**:
    - [ ] Run `Channel: Cache` workflow.
    - [ ] Run `./demo.sh cache ...`
    - [ ] Verify partial hex match.
- [ ] **Timing Demo**:
    - [ ] Run `Channel: Timing` workflow.
    - [ ] Run `./demo.sh timing ...`
    - [ ] Verify bitstring.
- [ ] **Defense Demo**:
    - [ ] Run `./demo.sh check-entropy poc/encoder.py`.
    - [ ] Show `defender/artifact_name_policy.regex`.
