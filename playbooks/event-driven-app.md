# Event-driven app: public service, Pub/Sub, private worker

Rules in [AGENTS.md](../AGENTS.md) apply.

**Use for:** accepting a request quickly and doing the slow work in the background.
**Skills:** `google-cloud-solution-event-driven-decoupling`, `google-cloud-recipe-auth`,
`gcloud`, `cloud-run-basics`, `cloud-run-alert-configuration`

## Identities

| Service account | Roles |
| :--- | :--- |
| Web | `roles/datastore.user` (project), `roles/pubsub.publisher` (topic) |
| Worker | `roles/datastore.user` (project) |
| Push invoker | `roles/run.invoker` (worker service only) |

## Build, in this order

1. APIs (ask first): `run`, `pubsub`, `firestore`, `cloudbuild`, `artifactregistry`,
   `monitoring`, `iam`.
2. List Firestore databases. Reuse `(default)` if it exists; create it only if it does not.
3. Create the topic, the service accounts and the bindings above.
4. Write the two services in separate folders, each with its own Dockerfile. Test locally.
5. Deploy the **worker** first with `--no-allow-unauthenticated`. The subscription
   needs its URL.
6. Grant the push invoker `roles/run.invoker` on the worker.
7. Create the push subscription with `--push-endpoint=WORKER_URL/pubsub/push` and
   `--push-auth-service-account`.
8. Deploy the web service.

## Design rules

- Cloud Run IAM is what protects the worker. Checking in code that a `Bearer` header
  exists is not authentication; use it only as a local test guard.
- Pub/Sub can deliver a message more than once. Make the worker safe to repeat.
- Saving the record and publishing the message are two steps. If publishing fails, the
  record is stranded. Return an error the client can retry, or re-publish pending records.
- Return 2xx only when the work is done. Other statuses trigger a retry.
- For work that must not be lost, add backoff and a dead-letter topic. See
  [production-architecture](production-architecture.md).

## 5xx alert

Write the alert in PromQL. Google no longer recommends MQL. Compare 5xx responses
with all responses; a bare count above 0.05 fires on ordinary traffic.

```hcl
condition_prometheus_query_language {
  query               = <<-EOT
    sum(rate(run_googleapis_com:request_count{monitored_resource="cloud_run_revision",service_name="SERVICE",response_code_class="5xx"}[5m]))
    /
    sum(rate(run_googleapis_com:request_count{monitored_resource="cloud_run_revision",service_name="SERVICE"}[5m]))
    > 0.05
  EOT
  duration            = "300s"
  evaluation_interval = "60s"
}
```

Run `terraform validate` and test the query in Metrics Explorer before applying. Tell
the user if no notification channel is attached, because nobody will be notified.

## Verify

| Check | Expected |
| :--- | :--- |
| Anonymous request to the worker URL | 403 |
| Invalid order | 422 |
| Valid order | `RECEIVED`, then `READY` within seconds |
| Invokers on the worker | Push invoker only |
| User-managed keys on all three accounts | 0 |

## If orders stay `RECEIVED`

1. Look for 401 or 403 push errors in the worker's request logs.
2. Confirm the invoker binding and the endpoint path.
3. If the Pub/Sub service agent was enabled on or before April 8, 2021, it also needs
   `roles/iam.serviceAccountTokenCreator`. Later ones already have the permission.
