---
title: Open Cloud Apps and Webhooks
date: 2026-12-28
tags: [engine, cloud, security]
status: researched
---

# Open Cloud Apps and Webhooks

Open Cloud is Roblox's web API. Your own scripts use an API key; an app used by other creators uses OAuth 2.0; webhooks tell your server when something happens.

## Which one
| Need | Use |
|---|---|
| Your own build or data script | API key with the smallest scopes, limited to your game and IP where possible |
| A tool other people sign in to | OAuth 2.0 authorisation code flow with PKCE (you must be ID verified) |
| React to refunds, subscriptions, deletion requests | Webhook |

## Webhook steps
1. Creator Hub → your game → **Configurations → Webhooks → Add Webhook**. Set a secret.
2. Answer with a 2XX within 5 seconds, then do the work. Failed deliveries are retried 5 times.
3. Verify `roblox-signature` (`t=<time>,v1=<signature>`): HMAC-SHA256 of `time.body` with your secret, Base64. Refuse old timestamps.
4. Handle the same event twice safely.

```python
import base64, hashlib, hmac, time

def verified(header: str, raw_body: bytes, secret: str, now: float | None = None) -> bool:
    fields = dict(part.split("=", 1) for part in header.split(",") if "=" in part)
    stamp, signature = fields.get("t", ""), fields.get("v1", "")
    if not stamp.isdigit() or abs((now or time.time()) - int(stamp)) > 300:
        return False
    expected = base64.b64encode(hmac.new(secret.encode(), stamp.encode() + b"." + raw_body, hashlib.sha256).digest())
    return hmac.compare_digest(expected, signature.encode())
```

Use the request body exactly as received. Parsing and re-writing the JSON can change it and break the check.

## Common mistakes
- A key or secret in a script, a repository or a client.
- No signature check, so anyone who finds the URL can send fake refunds.
- One key with every permission.

## How to test
Send a signed test body, then change one byte and the timestamp: only the first may pass. Use the test button on the webhook page. **The function above was run locally with made-up values; it was not run against Roblox.**

## References
- [OAuth 2.0 overview](https://create.roblox.com/docs/en-us/cloud/auth/oauth2-overview.md) — official docs · opened 2026-12-28
- [Webhook notifications](https://create.roblox.com/docs/en-us/cloud/webhooks/webhook-notifications.md) — official docs · opened 2026-12-28

Written from the official Roblox Creator Docs (CC BY 4.0), reworded and shortened.

See also: [[Open Cloud APIs]] · [[HttpService and External APIs]] · [[Player Data Rights and Service Limits]] · [[Refunds Chargebacks and Purchase Support]]

Links: [[Engine Guides MOC]] · [[00 Home]]
