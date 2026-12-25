# A smaller cloud bill

Rules in [AGENTS.md](../AGENTS.md) apply.

**Use for:** finding what a project spends money on, and cutting it safely.
**Skills:** `google-cloud-waf-cost-optimization`, `cloud-run-basics`, `gcloud`

**Lesson example:** the project used for the earlier lessons.

Look first and change nothing. You usually cannot see the amounts, so ask the user to open
**Billing > Reports** in the console, group by service, and read you the top five. Never guess a
saving: give a number only if it comes from their report or a current price page.

## Look

Run these with `--project`, and a `--region` or `--location` where needed:

| Check | Command | Look for |
| :--- | :--- | :--- |
| Services | `gcloud run services list --format=json --limit=50` | Minimum instances above 0, CPU always on, no maximum |
| Old images | `gcloud artifacts repositories list --limit=50` | Size, and no cleanup policy |
| Files | `gcloud storage buckets list --format=json --limit=50` | No lifecycle rule on temporary files |
| Databases and machines | `gcloud sql instances list`, `gcloud compute instances list` | Anything running that nobody uses |
| Google's own advice | `gcloud recommender recommendations list --recommender=google.run.service.CostRecommender` | Needs the Recommender API (ask first) |

Then ask about AI use: which model, how long the prompts are, and whether answers are reused.

## Report

Give one short table: what it is, why it costs money, the fix, what could go wrong, and how to
undo it. Put the biggest item from their billing report first. Mark each fix:

- **Safe:** nothing a user would notice, such as removing old images
- **Trade-off:** for example, zero minimum instances saves money but slows the first visit
- **Ask the owner:** anything you did not create

Wait for the user to choose. Never delete something because it looks unused.

## Fix

- **Idle services:** `gcloud run services update SERVICE --min=0`. Add `--max` if there is none.
- **Old images:** a policy that keeps the 5 newest and deletes those over 30 days. Start with
  `--dry-run`, and review what it would delete before turning it on:

  ```json
  [
    {"name": "keep-5", "action": {"type": "Keep"}, "mostRecentVersions": {"keepCount": 5}},
    {"name": "old", "action": {"type": "Delete"}, "condition": {"olderThan": "30d"}}
  ]
  ```

  Then `gcloud artifacts repositories set-cleanup-policies REPOSITORY --policy=FILE --dry-run`.
- **AI use:** try a smaller model on real examples and compare the answers before switching.
- **A budget alert** (a billing change, so ask first and agree the amount):

  ```bash
  gcloud billing budgets create --billing-account=ACCOUNT --display-name=NAME \
    --budget-amount=AMOUNT --filter-projects=projects/PROJECT_ID \
    --threshold-rule=percent=0.5 --threshold-rule=percent=0.9 --threshold-rule=percent=1.0
  ```

**A budget only sends email. It does not stop spending.** Say this clearly. What limits spending
is `--max`, quotas and turning things off.

## Verify

1. Read each changed setting back, and open the app to check that it still works.
2. Show the budget and its thresholds.
3. Agree a date to look at the billing report again. Charges can take a day or more to appear, so
   never claim a saving today.
