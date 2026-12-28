# TicketRouter runbook

## What it is

An English support queue suggestion tool. Review all predictions before acting, particularly refunds and returns.

## URL and health check

Local rehearsal only. The public address and checks remain pending.

Check http://127.0.0.1:8000/health on the serving laptop. Expect HTTP 200, status ok, six queues and run ID 5e39e7f8f25947f68006cef75a48dcb4. Use manual routing if unavailable.

## How to deploy

For the local demo, restore the approved model export and follow the [README](../README.md). Test one billing request and verify its run ID. Public availability remains unverified.

## How to roll back

1. Record the current run ID. In MLflow, point the `champion` alias to the previous version that passed the gate.
2. Stage that alias again, restart the service with the restored files and check `/health` for the expected run ID and six queues.
3. Send a known example to `/predict`. Verify its run ID and expected response. If either check fails, use manual routing and notify the maintainer.

The original v1 and v2 share a run ID. For a safe local rehearsal, run `python -m scripts.rehearse_registry` from the project root with the saved model, both prepared CSVs and training dependencies. It creates a separate MLflow database under `build/`. The [local record](../metrics/registry_drill.json) shows a switch to the trial model and a return to the original weights. The probe changed from Technical Support to Product Support and back.

## How to check for drift (and how often)

Daily and after releases, compare the latest 150 predictions against the 4,257 reference rows. Use `python -m monitoring.drift_report --tail 150 --fail-on-drift` with the prepared test data and matching model. Inspect reports/drift.html. Investigate two or more features with p below 0.05.

## When to retrain

Check newly labelled examples. If routing errors persist, update the training set, rerun the pipeline, evaluate independently and repeat the gate.

## Who to call

Notify the project maintainer for outages and the mentor for release decisions. Include the time, version and error summary. Exclude ticket text and credentials.
