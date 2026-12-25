# Upload app: Cloud Run and private Cloud Storage

Rules in [AGENTS.md](../AGENTS.md) apply.

**Use for:** a web page where people upload files and see recent ones.
**Skills:** `google-cloud-recipe-auth`, `gcloud`, `cloud-run-basics`,
`google-cloud-storage-bucket-architect`

## Build

1. APIs (ask first): `run`, `storage`, `cloudbuild`, `artifactregistry`, `iam`.
2. Create a private bucket, as in [everyday-tasks](everyday-tasks.md#private-bucket).
3. Create one service account. Grant it `roles/storage.objectUser` on that bucket only.
4. Write the app:
   - Allow a fixed list of types. The browser's `Content-Type` can be forged, so
     check the file's leading bytes too.
   - Enforce the size limit while reading. Do not load the whole file and then measure it.
   - Drop any path from the filename, replace unsafe characters, and add a unique prefix.
   - Escape captions and filenames in HTML. Send `nosniff`, a CSP and `X-Frame-Options`.
   - Sort by upload time to show recent files. Cloud Storage lists by name, so taking
     the first 20 of randomly prefixed names does not return the newest 20.
   - Use a local folder when the bucket variable is unset.
5. Test locally, then deploy with the service account, the bucket name as an
   environment variable, and the instance cap.

## Verify

| Check | Expected |
| :--- | :--- |
| Upload an allowed file | Success, and the object is in the bucket |
| Upload a `.sh` file | 400 |
| Upload a script renamed to `.png` | 400 |
| Upload a file over the limit | 400 or 413 |
| Filename `../x.txt` | Stored with no `..` |
| Caption `<script>alert(1)</script>` | Shown as text |
| `/health` | 200 |
| Service account's user-managed keys | 0 |

## If it fails

- **403 on upload:** the binding is missing or on a different bucket.
- **Source deploy fails at build:** Cloud Build or Artifact Registry is not enabled or
  was enabled seconds ago, or the build account lacks `roles/run.builder`.
- **`No module named multipart`:** add `python-multipart`.
