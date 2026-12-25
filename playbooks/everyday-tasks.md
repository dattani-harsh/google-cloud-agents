# Everyday tasks

Rules in [AGENTS.md](../AGENTS.md) apply.

## Private bucket

Skills: `google-cloud-storage-basics`, `google-cloud-storage-bucket-architect`

```bash
gcloud storage buckets create gs://BUCKET --project=PROJECT_ID --location=REGION --uniform-bucket-level-access --public-access-prevention --quiet
```

Bucket names are global. On a 409, add a suffix and update everything that uses the name.

**Verify:** `gcloud storage buckets describe` shows `uniform_bucket_level_access: true`
and `public_access_prevention: enforced`.

## BigQuery table and query

Skills: `bigquery-basics`, `bigquery-optimization`

1. Create the dataset with an explicit location, then the table with real types
   (`DATE`, `INT64`), not all strings.
2. Partition by date and cluster by the columns you filter on if the table will grow.
3. Dry-run the query, report the bytes, then run it.

**Verify:** the row count matches what you inserted.

## Static site on Cloud Run

Skill: `cloud-run-basics`

1. APIs (ask first): `run`, `cloudbuild`, `artifactregistry`, `iam`.
2. Create the page, a server config that listens on `$PORT` (Cloud Run sets it, normally to
   8080), and a Dockerfile. Return JSON `{"status":"ok"}` from `/health`.
3. Ask who should see the page. **Private** is the default: use
   `--no-allow-unauthenticated`. Use `--allow-unauthenticated` only if they choose **public**,
   and say that anyone with the link can open it.
4. Deploy with `gcloud run deploy SERVICE --source .`, a dedicated service account
   and the instance cap.

**Verify a public page:** `/` and `/health` both return 200 on the live URL.

**Verify a private page:** the live URL returns 403 in a browser. That is correct, so tell the
user before they open it. To see the page, run this and leave it running:

```bash
gcloud run services proxy SERVICE --project=PROJECT_ID --region=REGION --port=8080
```

Then open `http://localhost:8080`. `/` and `/health` both return 200 there. The first run may
need the `cloud-run-proxy` component, so ask before installing it. If port 8080 is busy, use
another one. Stop the proxy when they have finished looking.

`--min` and `--max` apply to the whole service and change without a new revision.
`--min-instances` and `--max-instances` apply to one revision. Prefer the first pair.

## Read logs

Skill: `cloud-logging-query-generation`

```bash
gcloud logging read 'resource.type="cloud_run_revision" AND resource.labels.service_name="SERVICE"' --project=PROJECT_ID --freshness=15m --limit=5 --format="table(timestamp,httpRequest.requestMethod,httpRequest.status,httpRequest.requestUrl)" --quiet
```

New entries can take 10 to 20 seconds to appear. If the result is empty, wait and
widen `--freshness` before concluding there are no logs.

## Clean up

1. List what you created in this task and the exact delete command for each.
2. Wait for approval, then delete.
3. Leave shared resources alone, including the `(default)` Firestore database,
   unless the user names them.

**Verify:** a filtered list for each resource type no longer shows them.
