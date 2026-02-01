# Demo Walkthrough Script (6-8 Minutes)

This script is designed for a live recording or presentation.

## Minute 0-1: Introduction & Setup
1.  **Show Repo:** Open the GitHub repository in the browser. Point out the `workflows/` folder.
2.  **Show Secret:** Briefly show the Settings > Secrets page (mask the value) to prove `MOCK_SECRET` exists.
3.  **Terminal:** Clear terminal. Export `GH_TOKEN` or ensure `gh` is logged in.

## Minute 1-3: Artifact Channel (High Bandwidth)
1.  **Narrate:** "First, we extract the secret and hide it in artifact filenames."
2.  **Action:** Run `gh workflow run gha_artifact_channel.yml`.
3.  **Wait:** While it runs, explain that the workflow is creating dummy files like `exfil-0-4865...`.
4.  **Action:** Once green, run the decoder:
    ```bash
    RUN_ID=$(gh run list -w "Channel: Artifacts" -L 1 --json databaseId -q '.[0].databaseId')
    python3 poc/decoder_artifacts.py --repo <USER>/<REPO> --run-id $RUN_ID
    ```
5.  **Result:** Show the recovered `MOCK_SECRET` printed in the terminal.

## Minute 3-5: Cache Channel (Side-Channel)
1.  **Narrate:** "Now, let's use the Dependency Cache as a Dead Drop. We will verify if a specific key exists."
2.  **Action:** Run `gh workflow run gha_cache_channel.yml`.
3.  **Explain:** "The workflow calculates the first byte of the secret and saves a cache key `exfil-0-<HEX>`."
4.  **Action:** Run the Oracle recovery script:
    ```bash
    python3 poc/cache_oracle_recover.py --repo <USER>/<REPO>
    ```
5.  **Result:** The script will iterate/probe and print "HIT: Index 0 = <HEX>".

## Minute 5-7: Timing Channel (Low Bandwidth, Stealth)
1.  **Narrate:** "Finally, the quietest channel. No files, no network calls. Just Time."
2.  **Action:** Run `gh workflow run gha_timing_channel.yml`.
3.  **Observe:** Click into the running workflow in the UI. Show "Process Bit 0" taking ~1s or ~10s.
4.  **Action:** Once finished, run the timing decoder:
    ```bash
    RUN_ID=$(gh run list -w "Channel: Timing" -L 1 --json databaseId -q '.[0].databaseId')
    python3 poc/decoder_timing.py --repo <USER>/<REPO> --run-id $RUN_ID
    ```
5.  **Result:** Show the binary string recovered.

## Minute 7-8: Persistence & Conclusion
1.  **Narrate:** "If we want to stay, we use persistence."
2.  **Action:** Show `gha_persistence_template.yml` file content. Highlight `workflow_run` trigger.
3.  **Closing:** "These channels bypass DLP because they look like normal CI traffic. Defenders must monitor behavioral metadata, not just network traffic."
