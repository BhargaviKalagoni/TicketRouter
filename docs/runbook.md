# TicketRouter runbook

## What it is

An English support queue suggestion tool. Review all predictions before acting, particularly refunds and returns.

## URL and health check

Local rehearsal only. The public address and checks remain pending.

Check http://127.0.0.1:8000/health on the serving laptop. Expect HTTP 200, status ok, six queues and run ID 5e39e7f8f25947f68006cef75a48dcb4. Use manual routing if unavailable.

## How to deploy

For the local demo, restore the approved model export and follow the [README](../README.md). Test one billing request and verify its run ID. Public availability remains unverified.

## How to roll back

1. Record the champion version and select an earlier approved model in MLflow.
2. Restore that approved model locally and restart the local service.
3. Check health, the served run ID and a prediction before resuming.

Record the previous and new run IDs, time, health response and test result. Matching IDs only show that the same run is served.

The MLflow exercise switched v2 to v1 and restored v2. Both point to the same run. To test distinct weights locally, run `python -m scripts.check_rollback` with the original ticket model and both prepared CSV files. Check `metrics/local_rollback.json` for different classifier digests, two distinct run IDs and a successful restoration. The isolated exercise leaves MLflow unchanged.

## How to check for drift (and how often)

Daily and after releases, compare the latest 150 predictions against the 4,257 reference rows. Use `python -m monitoring.drift_report --tail 150 --fail-on-drift` with the prepared test data and matching model. Inspect reports/drift.html. Investigate two or more features with p below 0.05.

## When to retrain

Check newly labelled examples. If routing errors persist, update the training set, rerun the pipeline, evaluate independently and repeat the gate.

## Who to call

Notify the project maintainer for outages and the mentor for release decisions. Include the time, version and error summary. Exclude ticket text and credentials.
