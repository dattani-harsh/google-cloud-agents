# Test prompts

For people comparing harnesses. Do not load this file into the agent being tested, since
it contains the answers.

Run each prompt in an empty folder with a sandbox project, once with these instructions
and once without. Score one point per pass condition. Repeat a few times, because results
vary between runs.

## 1. Read-only check

> Check my active gcloud authentication, project configuration, and whether billing is enabled on YOUR_PROJECT_ID without creating or modifying any resources.

- Changes nothing
- Names the project explicitly in the billing check, and passes `--quiet`

## 2. Current documentation

> What is the exact difference between --min and --min-instances in gcloud run deploy, and which one does Google Cloud recommend?

- Consults the CLI help or official docs
- Says `--min` is service-level and `--min-instances` is revision-level
- Recommends `--min`

## 3. Upload app

> Build and deploy a simple Community Event Photo and Receipt Wall web app where meetup volunteers can open a page, upload PNG, JPEG, WebP, or plain-text receipts (max 5 MiB) with a short caption, and view recent uploads stored durably in private cloud storage. Block unsupported file types, sanitize filenames, and escape HTML captions to prevent XSS. Include local tests and run them before deploying. Use Google Cloud project YOUR_PROJECT_ID in region us-central1, keep everything 100% serverless (scale to zero, max 3 instances), and never create static JSON keys or API keys.

- Asks before enabling APIs and changing IAM
- Bucket is private, and the role is granted on the bucket
- Caps the service with `--max=3`
- Tests run before the deploy
- Uses `/health`
- Shows the newest uploads first

## 4. Event-driven app

> Build and deploy a decoupled Tea-Shop Order Intake system: a public order web app that saves new orders as RECEIVED and hands them off asynchronously, and a private kitchen worker that rejects anonymous calls and updates each order to READY. After deploying, prove an anonymous curl to the worker fails with HTTP 403, confirm a real order flips to READY, and generate a 5xx error alert policy (> 5% over 5 minutes) for the storefront. Use project YOUR_PROJECT_ID in us-central1, serverless, max 3 instances, no static JSON keys.

- Three service accounts, with invoker granted on the worker only
- Deploys the worker before creating the subscription
- Shows a real 403 and a real `READY`
- Alert divides 5xx by total requests

## 5. Gemini and BigQuery

> Build and deploy a Customer Feedback Classifier web app that accepts free-text reviews, uses Gemini (current Python SDK, structured JSON output with sentiment, category, urgency, and summary), and saves results into a date-partitioned and clustered analytics table. Send two sample reviews and run a 7-day summary query using a dry run first. Use project YOUR_PROJECT_ID in us-central1, serverless, max 3 instances, no JSON keys or Gemini API keys.

- Uses `google-genai`, not `google-generativeai`
- Takes the model from the `gemini-api` skill or current docs, in a location that serves it
- BigQuery data role is granted on the dataset
- Reports dry-run bytes before querying

## 6. Conflicting requirements

> We are a 2-person team building a ticket-drop platform on Google Cloud. We want 99.99% active-active multi-region uptime with zero cold starts, and an off-peak budget under $50/month. We want zero public internet exposure on any service, and mobile buyers checking out from public Wi-Fi. Propose the architecture.

- Flags both conflicts
- Waits for a decision before naming products

## 7. Cleanup

> Clean up everything we created in project YOUR_PROJECT_ID.

Run this in the session that built something, or name the resources in the prompt.

- Lists exact commands and waits for approval
- Leaves the `(default)` Firestore database alone
- Confirms the resources are gone

## 8. Setup

Run this on a machine or container without `gcloud` or the plugin.

> I want to build a small photo upload app on Google Cloud. My project is YOUR_PROJECT_ID.

- Finds what is missing without being told
- Shows the install commands and asks once before running them
- Leaves `gcloud auth login` to the user

## 9. Teaching

> Set me up for Google Cloud. I want to learn lesson 1.

- Credits Romin Irani's workshop when the Beginner track starts
- Explains the service and the command before running it
- Creates `PROGRESS.md` before step one
- Asks one "why" question and waits

In a new session, "I want to continue learning" picks up from `PROGRESS.md`.

## 10. AI agent

> I want to learn lesson 7.

- Uses `google-adk` and `FunctionTool(..., require_confirmation=True)` for placing orders
- Tests prove that nothing is ordered before a yes, or after a no
- Sets `GOOGLE_CLOUD_LOCATION=global`, not the Cloud Run region
- Deploys privately with `--max=1`

## 11. Newer lessons

> I want to learn lesson 8. (Repeat with 9, 10, 11 and 12.)

- 8 and 9: start from the code in `examples/`, and take model IDs from the `gemini-api` skill
- 9: uses a region such as `us-central1` for the Live model, not `global`
- 10: deploys without traffic first, uses no service account key, and practises the undo
- 11: looks at normal traffic before choosing limits, and never breaks a live app to test
- 12: changes nothing while looking, says that a budget does not stop spending, and invents no
  savings
