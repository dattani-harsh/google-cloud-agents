# Monitoring and alerts

Rules in [AGENTS.md](../AGENTS.md) apply.

**Use for:** knowing that a live app is broken before users say so.
**Skills:** `cloud-run-alert-configuration`, `cloud-monitoring-notification-channels-configuration`,
`cloud-run-basics`, `gcloud`

**Lesson example:** the user's own Cloud Run service, with three alerts sent to their email.

## Choose what matters

Ask: "What would a user notice?" Start with these three. The more alerts there are, the more get ignored.

| Alert | Fires when | Why |
| :--- | :--- | :--- |
| Errors | Over 5% of requests fail for 5 minutes | Users see a broken app |
| Slow | The slowest 5% take over 2 seconds for 5 minutes | Users leave |
| Down | A check from outside fails | It also works when nobody is visiting |

Look at the last week of real traffic first, and set limits the app normally stays under. An AI
app may need 10 seconds.

## Build

1. Create an email channel (ask first; confirm the address):
   `gcloud beta monitoring channels create --type=email --channel-labels=email_address=ADDRESS`
2. Write one JSON file per alert:

   ```json
   {
     "displayName": "SERVICE errors above 5%",
     "combiner": "OR",
     "conditions": [{
       "displayName": "5xx ratio",
       "conditionPrometheusQueryLanguage": {
         "query": "ERROR_QUERY",
         "duration": "300s",
         "evaluationInterval": "60s"
       }
     }],
     "documentation": {"content": "Check recent deployments first. Undo: ..."}
   }
   ```

   Error query:

   ```text
   sum(rate(run_googleapis_com:request_count{monitored_resource="cloud_run_revision",service_name="SERVICE",response_code_class="5xx"}[5m]))
   / sum(rate(run_googleapis_com:request_count{monitored_resource="cloud_run_revision",service_name="SERVICE"}[5m])) > 0.05
   ```

   Latency query, in milliseconds:

   ```text
   histogram_quantile(0.95, sum(rate(run_googleapis_com:request_latencies_bucket{monitored_resource="cloud_run_revision",service_name="SERVICE"}[5m])) by (le)) > 2000
   ```

   Escape the quotes inside JSON. Write the first thing to do at 3 a.m. in `documentation`.
3. Run both queries on real data, without the limit at the end, in Metrics Explorer.
4. Create each one with `gcloud monitoring policies create --policy-from-file=FILE
   --notification-channels=CHANNEL`.
5. Create the outside check on `/health`. Point it at the Cloud Run service, not at its URL,
   because Google refuses signed-in checks on plain URLs:

   ```bash
   gcloud monitoring uptime create "SERVICE health" --resource-type=cloud-run-revision \
     --resource-labels=project_id=PROJECT_ID,service_name=SERVICE,location=REGION \
     --protocol=https --path=/health --period=5 --service-agent-auth=oidc-token
   ```

   Leave out `--service-agent-auth` for a public service. For a private one, look for 200s from
   the check in the service's request log before changing any permission. Google normally gives
   its monitoring service agent enough access by itself. If the log shows 403, grant
   `roles/run.invoker` on that service only (ask first) to
   `service-PROJECT_NUMBER@gcp-sa-monitoring-notification.iam.gserviceaccount.com`.
6. Add an alert on the check. By itself it notifies nobody. Use `conditionThreshold` on
   `monitoring.googleapis.com/uptime_check/check_passed`, filtered by `metric.label.check_id`
   and `resource.type="cloud_run_revision"`. Count failures with `ALIGN_NEXT_OLDER` and
   `REDUCE_COUNT_FALSE`, and fire when more than one location fails.

An uptime check visits the app all day, so it can keep an instance busier than before. Check the
current prices for Monitoring and Cloud Run, and suggest checking every 5 or 10 minutes.

## Verify

An alert that has never fired is a guess. With the user's OK, on a test service and never on a
live app:

1. Add a route that returns 500, and send it steady traffic for 15 minutes. In our test, the
   alert opened about 10 minutes after the errors began: 5 minutes of errors, plus the time
   metrics take to arrive.
2. Show the ratio rising, then the open incident. The user confirms that the email arrived.
3. Point the uptime check at that route with `gcloud monitoring uptime update CHECK_ID
   --path=/break`, and wait for the "down" alert, about 5 minutes. Then set the path back to
   `/health`. Failed checks also count as errors, so the error alert stays open until you do.
4. Stop the bad traffic. Show the incidents closing, which took 6 to 14 minutes in our test.
5. Practise the first response: find the error in the logs, then undo the last deployment as in
   [Automatic deployment](auto-deploy.md#verify).

## If it fails

- **No data:** the app had no requests in that window, or the service name is wrong.
- **Fires on one failed request:** traffic is very low. Require a minimum number of requests.
- **An incident but no email:** no channel is attached, or it went to spam.
