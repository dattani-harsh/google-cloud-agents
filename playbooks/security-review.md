# Security review

Rules in [AGENTS.md](../AGENTS.md) apply. This playbook is **read-only**: propose fixes,
and make them only if the user asks.

**Use for:** checking a working prototype before real users or data reach it.
**Skills:** `google-cloud-waf-security`, `iam-helper-for-code-aware-access`, `gcloud`

## 1. Ask before advising

Skip anything already answered:

- Who should be able to call this: anyone, signed-in users or staff?
- What personal or regulated data could it receive?
- What would abuse cost? Consider model calls, storage and scaling.
- Are customer-managed encryption keys or audit logs required?

## 2. Compare the code with its permissions

List the Google Cloud calls the code makes, the narrowest role for each, and the scope it
can be granted at. Compare that with the roles actually granted, and flag the difference.

## 3. Check the live project

Use compact, filtered output:

1. Buckets without uniform access or enforced public access prevention.
2. Service accounts with user-managed keys
   (`gcloud iam service-accounts keys list --managed-by=user`).
3. Cloud Run services that `allUsers` can invoke.
4. Services running as the default Compute Engine account.

If you lack permission for a check, report it as not checked, never as passed.

## 4. Report

Give a table of priority, finding, evidence and fix. Evidence is a file and line or a
command result. Tie each finding to a real resource.

| Common gap | Usual fix |
| :--- | :--- |
| Public endpoint calling a paid model | Sign-in or Identity-Aware Proxy, or a load balancer with Cloud Armor rate limits. Keep the instance cap |
| Raw personal data in storage | Drop or hash fields; inspect with Sensitive Data Protection before storing |
| User text sent to a model | Strict output schema, separate system instruction, input cap; consider Model Armor |
| Project-wide data roles | Move the grant to the dataset, bucket or topic |
| No record of data access | BigQuery Data Access audit logs |

Match the advice to the risk. Do not recommend customer-managed keys or VPC Service
Controls without a requirement that calls for them.
