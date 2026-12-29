---
name: knowledge-synthesis
description: Combine findings from several sources (communities, repos, vault notes, docs) into evidence-labelled conclusions, spot contradictions and outdated advice, and turn them into vault notes, skills or standards. Use for "synthesise the research", "compare these approaches", "what is the best practice for X across sources".
---
Paths below are relative to the Dev OS root. In the Claude Code plugin that is `${CLAUDE_PLUGIN_ROOT}`. Otherwise it is the folder that contains the `.claude/skills/` folder this file is in.

# Knowledge synthesis

## Inputs and outputs
- Inputs: private research notes in `local/`, inventory records, vault search results (`vault-research`), official Roblox or Blender docs.
- Outputs: vault notes in `vault/` (folder `15 Engineering Practice` or the matching area), updated skills or standards in `docs/`, and `docs/mission/KNOWLEDGE_EXTRACTION.md` entries.

## Procedure
1. **Collect** 2+ sources per topic. One source gives a lead, not a conclusion.
2. **Normalise** each claim: problem, approach, evidence label, source date, who or what it came from (kept private if a person).
3. **Compare.** Group by problem. Mark: agreement, contradiction, different solutions, rare technique, likely outdated (check against official docs; Roblox APIs change).
4. **Weigh.** Official docs and things you ran beat creator claims. Say which was run: `tested` only with evidence.
5. **Conclude.** For each important finding write: problem; approaches; evidence and sources; pros and cons; limits; security or compatibility concerns; strongest practical conclusion; where it applies in the Dev OS. Separate "sources agree" from "my analysis".
6. **Integrate.** New vault notes follow `vault/AGENTS.md` (frontmatter, References, Links footer, `status`). Link to the skills that use them and from the skill to the note. Do not combine techniques that conflict without saying so.
7. **Check.** `python3 -I vault/_tools/vault.py check`, `scripts/check.sh`, update `docs/SKILL_REGISTRY.md`, `CHANGELOG.md`.

## Rules
- Public text paraphrases, names no people, quotes at most one short line.
- Mark `(unverified)` where you could not confirm.
- Never promote an opinion to a standard. Never mark `verified` without a run or a checked reference.
