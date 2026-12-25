# Automatic deployment

Rules in [AGENTS.md](../AGENTS.md) apply.

**Use for:** a push to GitHub that tests the app and puts it on Cloud Run, with a quick undo.
**Skills:** `google-cicd-pipeline-design`, `cloud-build-basics`, `google-cloud-recipe-auth`,
`cloud-run-basics`, `gcloud`

**Lesson example:** the user's lesson 1 page, or any Cloud Run service whose code is on GitHub.
The service must already exist: Cloud Run refuses `--no-traffic` on a first deployment.

## Design

Push to `main`, then: run tests, build an image, deploy it **without traffic**, check its health,
move traffic. If any step fails, users stay on the old version. Explain this before building.

```yaml
steps:
  - name: python:3.12-slim
    entrypoint: bash
    args: [-c, "pip install -r requirements.txt pytest && python -m pytest"]
  - name: gcr.io/cloud-builders/docker
    args: [build, -t, "${_IMAGE}:$SHORT_SHA", .]
  - name: gcr.io/cloud-builders/docker
    args: [push, "${_IMAGE}:$SHORT_SHA"]
  - name: gcr.io/google.com/cloudsdktool/cloud-sdk:slim
    entrypoint: gcloud
    args: [run, deploy, "$_SERVICE", "--image=${_IMAGE}:$SHORT_SHA", "--region=$_REGION",
           --no-traffic, --tag=candidate, "--startup-probe=httpGet.path=/health", --quiet]
  - name: gcr.io/google.com/cloudsdktool/cloud-sdk:slim
    entrypoint: gcloud
    args: [run, services, update-traffic, "$_SERVICE", --to-latest, "--region=$_REGION", --quiet]
options:
  logging: CLOUD_LOGGING_ONLY
```

`_IMAGE` is `REGION-docker.pkg.dev/PROJECT/REPOSITORY/NAME`. The startup probe makes the deploy
step fail if `/health` does not answer. Change the test step for other languages.

## Build

1. Check that the tests pass and the image builds locally. Commit `cloudbuild.yaml`.
2. APIs (ask first): `cloudbuild`, `developerconnect`, `secretmanager`, `artifactregistry`,
   `run`, `iam`.
3. Create a Docker repository in Artifact Registry.
4. Create one build service account (ask first), with:
   - `roles/artifactregistry.writer` on that repository
   - `roles/run.developer` on the service
   - `roles/iam.serviceAccountUser` on the **service's** own service account
   - `roles/logging.logWriter` and `roles/developerconnect.readTokenAccessor` on the project
5. Connect GitHub with `gcloud developer-connect connections create`. The user opens the link it
   returns and approves access to **this repository only**. The skill lists the roles that
   Google's own service agents need. Show them in the same approval.
6. Create the trigger with `gcloud builds triggers create developer-connect`, for `^main$`, with
   the build service account. Offer `--require-approval`, which waits for a person each time.

Never put a service account key in GitHub. This design needs none.

## Verify

1. Push a small visible change. Show the build steps and the new revision serving traffic.
2. Push a change that breaks a test. The build fails and users see no difference.
3. Break `/health` on purpose. The deploy step fails and the old revision keeps the traffic.
4. **Practise the undo:** list revisions, then
   `gcloud run services update-traffic SERVICE --to-revisions=OLD_REVISION=100`. Time it.
5. Fix the code and push. `--to-latest` moves users forward again.

## If it fails

- **Build refuses to start, mentions `logs_bucket`:** `CLOUD_LOGGING_ONLY` is missing.
- **`actAs` or `serviceAccountUser` error:** the role is missing on the service's own account.
- **Nothing happens on push:** check the branch pattern and the trigger's region.
- **New code is live but users see the old page:** traffic is pinned by an earlier undo.
