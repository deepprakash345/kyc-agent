# kyc-agent

A demo KYC / identity-verification agent used to exercise the Self-Healing Agents service
across all four detection categories. `kyc_agent/agent.py` contains **four injected bugs**, one
per category, each tagged with a `# BUG(<category>):` comment.

| Category | Function | Defect |
|---|---|---|
| `error_cluster` | `validate_document` | Assumes expiry field exists/ISO-formatted → malformed docs raise hard failures. |
| `retry` | `verify_identity` | No request token / result cache, so transient provider delays resubmit the same verification. |
| `loop` | `poll_verification` | Only "approved" exits and no attempt cap; stuck cases poll forever. |
| `resource_anomaly` | `screen_watchlist` | Unbounded full scan with no match cutoff → latency/token blow-ups. |

## Use it in the demo

Register this repo as an action (the `index_name` must match the ingested spans' index):

```bash
curl -X POST localhost:8000/v1/actions -H 'content-type: application/json' \
  -d '{"index_name":"kyc-agent","repo_url":"https://github.com/deepprakash345/kyc-agent","repo_branch":"main"}'
```

Then emit synthetic traces covering all four categories for this agent:

```bash
python sample_agent/emit_spans.py --scenario all --index-name kyc-agent --sessions 40
```
