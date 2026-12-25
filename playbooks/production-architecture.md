# Production architecture

Rules in [AGENTS.md](../AGENTS.md) apply.

**Use for:** designing a system from a business brief, where a wrong early choice is costly.
**Skills:** `google-cloud-solution-architecture`, and the six `google-cloud-waf-*` skills:
`security`, `reliability`, `cost-optimization`, `operational-excellence`,
`performance-optimization`, `sustainability`

## 1. Requirements first

Do not name products or write code yet. Collect the traffic shape, availability target,
budget, data sensitivity and team size. Then look for requirements that conflict:

- 99.99% multi-region uptime with no cold starts, on a very small budget
- no public exposure, but customers on the open internet

State each conflict, offer realistic options, and **wait for the user to choose**.

## 2. Design

Deliver a solution guide with:

1. The agreed requirements and trade-offs.
2. Products, each with a reason, an alternative and a link to official docs.
3. A Mermaid diagram and a description of the main flow.
4. Specific controls for each of the six pillars.
5. Terraform, with expensive parts behind a variable that defaults to off.

## 3. Patterns for bookings and payments

- **No overselling:** check and decrement stock in one Firestore transaction. Return 409
  when sold out.
- **Safe retries:** require an `Idempotency-Key`. Store it in the same transaction and
  return the original result on a repeat.
- **No stranded orders:** a crash between commit and publish loses the message, and a
  plain replay will not resend it. Write an outbox record in the transaction, or
  re-publish on replay while the order is still pending.
- **Failure isolation:** push subscription with backoff (10s to 600s) and a dead-letter
  topic after 5 attempts. The Pub/Sub service agent needs `roles/pubsub.publisher` on the
  dead-letter topic and `roles/pubsub.subscriber` on the source subscription.
- **Repeat deliveries:** the worker must tolerate them. `roles/storage.objectCreator`
  cannot overwrite, so a retry that rewrites the same object fails with 403. Use
  `roles/storage.objectUser` on the bucket, or check whether the work is already done.
- **Tracing:** log one ID, such as `booking_id`, in every service.
- **Cost:** label every resource (`env`, `team`, `app`), scale to zero, and set storage
  lifecycle rules.

## 4. Check the Terraform

`terraform validate` does not catch missing permissions or missing pieces. Confirm that:

- every service account has a role for **every** product its code calls, including
  `roles/datastore.user` for Firestore
- a public service has an invoker binding, or the load balancer in front of it does the job
- a load balancer is complete: address, certificate, proxy, URL map and forwarding rule,
  not just a backend
- cached pages do not send `Cache-Control: no-store`, or Cloud CDN will not cache them
- failure-drill switches such as `simulate_pass_error` cannot be used by the public

Then run `terraform init -backend=false` and `terraform validate`. Show the plan and wait
for approval before applying.

## 5. Verify

| Check | Expected |
| :--- | :--- |
| Two buyers, one seat, at the same time | One 201, one 409 |
| Repeat the winner's key | 200, same booking ID, stock unchanged |
| Anonymous request to the worker | 403 |
| Force the worker to fail | Message reaches the dead-letter subscription after 5 attempts |
| Search logs by booking ID | Entries from both services |
| Bucket settings | Private, labelled, lifecycle rules present |

A local concurrency test with an in-memory lock does not test Firestore. Run the
two-buyer check against the deployed service too.
