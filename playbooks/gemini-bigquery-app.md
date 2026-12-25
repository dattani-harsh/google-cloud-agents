# Gemini and BigQuery app, with log debugging

Rules in [AGENTS.md](../AGENTS.md) apply.

**Use for:** turning free text into structured rows, and finding errors in Cloud Logging.
**Skills:** `gemini-api`, `bigquery-basics`, `bigquery-optimization`, `cloud-run-basics`,
`cloud-logging-query-generation`, `google-cloud-recipe-auth`, `gcloud`

## Build

1. APIs (ask first): `run`, `aiplatform`, `bigquery`, `logging`, `cloudbuild`,
   `artifactregistry`, `iam`.
2. Create the dataset and a table with `PARTITION BY event_date` and
   `CLUSTER BY urgency, category`.
3. Create one service account:
   - `roles/aiplatform.user` on the project
   - `roles/bigquery.dataEditor` on the **dataset**, not the project
   - `roles/bigquery.jobUser` on the project only if the app runs queries. Streaming
     inserts do not need it.

   ```sql
   GRANT `roles/bigquery.dataEditor` ON SCHEMA `PROJECT_ID.DATASET`
   TO "serviceAccount:SA_EMAIL";
   ```

4. Write the app, test it locally with a fake classifier, then deploy.

## Calling Gemini

- Use the `google-genai` package (`from google import genai`). Never use
  `google-generativeai`; it is retired.
- Authenticate through Google Cloud:
  `genai.Client(enterprise=True, project=..., location="global")`. Older examples use
  `vertexai=True`.
- Use the model the current `gemini-api` skill marks as the **default**, in a location it
  lists for that model. In December 2026 that is `gemini-helium`, served from `global` and
  `us`, not `us-central1`.
- Installed skills can be out of date. If yours still names `gemini-4-hydrogen` as the
  default, it is an old copy: use `gemini-helium` and tell the user to update the skill.
- Keep the model and location in environment variables, because they change.
- Pass a Pydantic model as `response_schema` with
  `response_mime_type="application/json"`. Use `Literal` for fixed choices.
- Validate the reply and handle failure. A reply can break a length limit or come back empty.
- Leave `temperature` unset unless you have a reason.
- Treat user text as data. Keep instructions in the system instruction and cap input length.

## Personal data

Store only the fields the user needs. Customer text can hold emails or card numbers, so
raise this before storing raw text, and never log it.

## Query

Filter on the partition column, dry-run, report the bytes, then run:

```sql
SELECT sentiment, category, urgency, COUNT(*) AS review_count
FROM `PROJECT_ID.DATASET.TABLE`
WHERE event_date >= DATE_SUB(CURRENT_DATE(), INTERVAL 7 DAY)
GROUP BY sentiment, category, urgency
```

A dry run can report 0 bytes just after streaming inserts. That does not mean the table is empty.

## Debug an error

```bash
gcloud logging read 'resource.type="cloud_run_revision" AND resource.labels.service_name="SERVICE" AND severity>=ERROR' --project=PROJECT_ID --freshness=30m --limit=10 --format="table(timestamp,severity,jsonPayload.trace_code,jsonPayload.reason,jsonPayload.hint)" --quiet
```

Report the trace code, the cause and the fix. Keep what the log says separate from what
you infer: a `hint` field is a clue, not proof. Check it against the schema or code.

If you add an endpoint that simulates errors, treat it as a test aid. Remove or protect
it before real use.

## Verify

| Check | Expected |
| :--- | :--- |
| "Charged twice, refund urgently" | NEGATIVE, BILLING, HIGH |
| "Arrived two days early, loved it" | POSITIVE, SHIPPING, LOW |
| Both rows in BigQuery | 2 rows |
| Simulated error | 500, and the same trace code found in the logs |
| API keys in code or environment | None |

## If it fails

- **404 on the model:** wrong location or model ID.
- **Other 403 from Gemini:** the API is off or `roles/aiplatform.user` is missing.
- **403 "requires an eligible paid billing account":** not a missing role. In our tests on
  25 December 2026, `gemini-helium` returned this for about half of the calls, while
  `gemini-3.8-flash` and `gemini-embedding-2` always worked on the same project. Repeat the call a
  few times. If only one model fails, tell the user and offer another current model. If every
  model fails, ask them to check that the billing account is a paid one, or to contact Google
  Cloud Billing support.
- **404 on the table:** the project, dataset or table variable does not match.
