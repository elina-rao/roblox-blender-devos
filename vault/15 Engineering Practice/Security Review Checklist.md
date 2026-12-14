---
title: Security Review Checklist
date: 2026-12-13
tags: [security, anti-exploit, checklist]
status: untested
---

# Security Review Checklist

Use before shipping any system that touches money, items, data, permissions or admin. Deep notes: [[Anti-Exploit Start Here]] · [[Security and Anti-Exploit]].

- [ ] Every RemoteEvent/RemoteFunction handler validates argument types, ranges and string length
- [ ] Handlers check player state, distance, cooldown and permission on the **server**
- [ ] No client decides prices, rewards, damage, ownership or rank
- [ ] Rate limits on every remote ([[Rate Limiting and Abuse Prevention]])
- [ ] RemoteFunctions never block the server on a client reply
- [ ] Purchases use `ProcessReceipt` correctly and grant idempotently ([[Skill - Roblox DataStore Safety]])
- [ ] Trading and inventory cannot duplicate items ([[Trading Systems Without Duplication]])
- [ ] Admin commands are permission-checked and audited ([[Admin Commands Done Safely - Permissions and Audit Logs]])
- [ ] No secrets, keys or private logic in client-readable locations
- [ ] Abuse tests run and results recorded ([[Testing Your Own Remotes - Fuzzing and Abuse Tests]])

The LihFolk plugin offers `/lihfolk:audit` and the `roblox-anti-exploit-review` skill for a ranked review; keep their findings in a *Test Report* note.

Links: [[Engineering Practice MOC]] · [[00 Home]]
