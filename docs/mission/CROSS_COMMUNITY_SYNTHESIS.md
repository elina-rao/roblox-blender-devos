# Cross-community synthesis (Phase 7)

Date: 2026-12-15. Method: `.claude/skills/knowledge-synthesis/SKILL.md`.
Inputs: private notes in `local/` (four Discord communities, read-only, list and top-of-thread level), the repo inventory, batch A (two MIT repos read as text), the existing vault and docs.
Rules kept: no people or servers named, everything paraphrased, nothing downloaded beyond approved batch A, nothing installed or run. Original authors and sources are recorded in the private notes in `local/` (gitignored).

## How to read this

- Evidence labels follow `CLAUDE.md` rule 4. Nothing here is `tested` or `verified` unless the row says so.
- "Sources agree" means two or more separate posts or communities said it. It does not mean it is true: all of them are creator claims.
- Recommendations are proposals. Nothing in this file changed a skill, standard or ADR.

## 1. What is actually reusable

| # | Finding | Sources agreeing | Evidence label | Already in the Dev OS? | Recommendation |
|---|---|---|---|---|---|
| F1 | AI-made Blender models only look right when a reference image is the source of truth; users without one report poor models | 3 communities (a prompt channel, a models forum, a free-kits thread) | CREATOR CLAIM, 3 sources agree; no run by us | Yes: `docs/workflows/REFERENCE_TO_ROBLOX_BUILD_WORKFLOW.md`, `blender-roblox` skill | Keep. Add one line to the workflow (proposal P1) |
| F2 | The weak spot: sides with no reference are guessed. A showcase compared reference and model only from the front; viewers asked about the back | 1 thread, plus the general "bad models" complaints | CREATOR CLAIM, 1 source (INFERENCE for the general rule) | Partly: Rule zero already has UNKNOWN and ESTIMATED; the workflow did not ask which sides have a reference | P1 APPLIED 2026-12-15 (step 1), using the existing labels |
| F3 | A side-by-side reference vs result image is how creators prove quality | 2 threads | DEMONSTRATED in posts (images), not by us | Partly: step 10 compares screenshots at the same angles; no render before export | P1 APPLIED 2026-12-15 (step 10). The check itself is planned, not run |
| F4 | UI: one style module, colours by role, fixed spacing steps, real named instances, button states, phone safe areas, contrast 4.5:1 | 1 prompt, matches common practice; the 4.5:1 figure is the WCAG 2 AA text value | CREATOR CLAIM for the prompt; the contrast figure is a DOCUMENTED standard (checked from memory, NEEDS VERIFICATION against the WCAG text before it goes into a standard) | Partly: vault `04 UI and GUI`; no Dev OS UI standard | P2 DEFERRED (see section 6) |
| F4b | Declarative UI library for Luau exists and is MIT | batch A read | VERIFIED for licence and file contents (we read them); functionality NOT TESTED | No | Reference only (ADR-20 batch A decision stands). Test in Studio before any use |
| F5 | One-remote cutscenes: server sends id and start time, clients play locally, always restore camera and controls | 1 prompt | CREATOR CLAIM; consistent with server-authority rule 1 | Guidance in `docs/research/DISCORD_COMMUNITY_RESEARCH.md` | Keep as guidance; write into `roleplay-systems` only after a Studio test |
| F6 | Vault and skill packs can carry malicious scripts; scan and read before importing | staff policy in one server + our own rule | DOCUMENTED CLAIM (server policy), consistent with `resource-inspection` | Yes | Keep. No change |
| F7 | Do not script a user account to scrape Discord: automation is against Discord's rules and can get the account terminated | quoted assistant answers in several replies | VERIFIED FACT 2026-12-15 against Discord's own pages (P4, see section 8) | Yes (manual read-only method, ADR-20) | Keep. Section 8 raises a question about our own method for the user |
| F8 | Users report trouble connecting Claude to Roblox Studio's MCP server | 1 help thread, plus our own run (no Studio instance connected) | CREATOR CLAIM. Our own 2026-12-14 run: no Studio listed until Studio was opened and signed in by hand, then it worked | ADR-09 | P3 APPLIED 2026-12-15 as a checklist: `docs/workflows/STUDIO_MCP_CONNECTION_CHECKLIST.md`. Not yet run as a checklist |
| F9 | Simpler prompts worked better for a Claude-driven VFX plugin | 1 author, in replies | CREATOR CLAIM, 1 source, single anecdote | Matches `4ghouls-prompter` "ask only what research could not settle" | No action |
| F10 | Generating one model took about 10 to 15 minutes in a closed beta of a "replication" skill | 1 author | CREATOR CLAIM, unreleased, unverifiable | No | Treat as an expectation only; no action |

## 2. Overlap and duplication

| Overlap | Items | Conclusion |
|---|---|---|
| Vault-building | Several "ultimate", "everything", "massive" vaults and a "make your own vault" prompt, all aimed at merging community skills | Same idea repeated, none released or checkable (the one with a download did not have one yet). Our `vault/` plus `vault-research` already covers it. Do not chase |
| Prompt helper | A "prompt manager" prompt that asks at most 5 questions | Same as the installed `4ghouls-prompter`. No new value |
| Video understanding | A frame-sheet skill for video to Studio | Same as the installed `video-understanding` and `watch-video` skills |
| Stylised packs | Zone builder, voxel animals, stud UI, treadmill and pull-up kits | Overlap each other and all target simulator or voxel styles, not realistic roleplay (ADR-18 focus). Low value |
| Reference to model | Three communities describe the same method | This is the one strong cluster (F1 to F3) |

## 3. Relevance to the vault architecture

- No finding needs a new vault area. F1 to F3 belong in `10 Reference Workflows` and `03 3D Assets and Models`; F4 in `04 UI and GUI`; F5 in `05 Animation and Cutscenes`. All of these exist.
- ADR-01 to ADR-20 are unaffected. Nothing found argues against the single-workspace, read-as-text or per-batch-approval decisions. The findings support ADR-20 (download only on approval) and ADR-09 (official Studio MCP, test places only).
- Vault notes were not written in this pass. The skill asks for them only after a conclusion is strong enough; the findings above are all single-community or untested. Writing them now would promote opinion to standard.

## 4. Candidate reusable skills (not created)

| Candidate | Would do | Evidence it is needed | Status |
|---|---|---|---|
| Reference-compare check (extend `blender-roblox`, not a new skill) | Render the model from the reference camera, put it next to the photo, list the sides that have no reference and mark them "guessed" | F1 to F3 | PROPOSED, needs the user's go-ahead and a Blender run to reach `tested` |
| UI standard note plus `luau-engineering` link | Style module, spacing steps, button states, contrast, phone safe areas | F4 | PROPOSED, needs WCAG check |
| Studio MCP connection checklist | What to check when Claude cannot reach Studio | F8 | PROPOSED, low priority |
| Anything wrapping a community plugin or pack | None | Every candidate is unreleased, alpha, for sale, or unlicensed | NOT PROPOSED |

## 5. Resources: where each stands

Detail, hosts and authors stay in `local/LOCAL_RESOURCE_INVENTORY.private.md`.

| State | Count | Notes |
|---|---|---|
| Discovered, nothing downloaded | 13 candidates | Includes one Studio plugin in alpha (executable code; author says updates are slow) and one experience-hosted voxel pipeline |
| Approved and downloaded | 2 (batch A, MIT repos) | Partly inspected, reference only, not integrated |
| Approved for integration | 0 | |
| Batches B and C | NOT approved | Still require an explicit answer from the user |

Two threads that looked like downloads (an "everything" vault and a zone builder pack) turned out to have no downloadable item visible in the threads' top posts. The zone pack's author says it is untested. Neither is worth an approval request now.

## 6. Proposals and decisions

The user decided on 2026-12-15: approve P1, P3 and P4; defer P2.

| # | Proposal | Decision | What was done |
|---|---|---|---|
| P1 | Mark sides with no reference; compare a render from the reference camera with the photo | APPROVED, APPLIED | Two sentences in steps 1 and 10 of `docs/workflows/REFERENCE_TO_ROBLOX_BUILD_WORKFLOW.md`. Uses the existing UNKNOWN and ESTIMATED labels instead of a new "guessed" label, so Rule zero stays the only label set. Not run on a real building |
| P2 | Short UI standard under `docs/standards/` | **DEFERRED, not implemented** | Nothing written. Reason: the contrast and spacing figures (F4) come from one creator prompt and from memory of WCAG. They must first be checked against official Roblox documentation (and the WCAG text for contrast). Revisit once that check is done |
| P3 | Studio MCP connection checklist | APPROVED, APPLIED as a checklist only | `docs/workflows/STUDIO_MCP_CONNECTION_CHECKLIST.md`. It claims no new connection: the checklist has not been run |
| P4 | Verify Discord's terms before citing F7 | APPROVED, DONE | Section 8 |

## 7. Gaps

- Phase 5 depth: forum threads were read at list or top level only. The three largest threads and the animator-tool thread were not read in depth. Other accessible servers are not mapped.
- No claim here was run by us. F1 to F3 would be tested by running the Blender pipeline on a real reference; that needs photos from the user (roadmap item).
- Official Roblox docs were not re-read in this pass for F4 to F5. This blocks P2.

## 8. Discord terms check (P4)

Checked 2026-12-15 against Discord's own pages. Terms of Service: effective 2026-12-15, last updated 2026-11-23 (about the first half read word for word; the rest only from a summary). Community Guidelines: effective 2025-09-29, read in full. The support article on self-bots could not be loaded (HTTP 403).

| Question | Answer | Evidence label |
|---|---|---|
| Is automating a user account allowed? | No. The Guidelines say not to use self-bots or user-bots, and that each account must belong to a human | VERIFIED FACT (Guidelines) |
| Is scraping allowed? | No, not without Discord's written consent, including by any robot, crawler, scraper or other automatic device | VERIFIED FACT (Terms) |
| What can happen? | Suspension or permanent removal of the account, with or without notice | VERIFIED FACT (Terms and Guidelines) |
| Are modified clients allowed? | The Terms forbid using unauthorized software designed to modify the services, and modifying Discord's software | VERIFIED FACT (Terms) |
| Are screen-reading or AI agents driving a client addressed? | Not named in the text read | VERIFIED FACT (absence, in the text read) |

What this means for F7: the claim is correct, and it may be cited.

What it means for our own method (INFERENCE, the user's decision): our reading uses computer use to operate Vesktop, a third-party Discord client. The Terms do not name AI agents, but two clauses come close. One forbids unauthorized software that modifies the services. The other forbids scraping by any automatic device without consent. Reading one channel by hand-like steps is not clearly covered, and not clearly allowed either. Until the user decides, treat Phase 5 as paused at its bounded pass. Lower-risk options: read through the official Discord client, or have the user read and paste.

**User decision, 2026-12-15 (ADR-21):** automated Discord research is PAUSED. The compliance status of AI-controlled Discord browsing is **unresolved**: it has not been found prohibited, and it has not been approved. Switching to the official client is not used as a workaround. The findings above are kept as written. Resume only on the user's new authorization.
