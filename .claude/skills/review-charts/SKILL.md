---
name: review-charts
description: Full review of the implementation charts by all five reviewer agents at once, merged into one report. Use when the user asks for a full review, or asks "the reviewers" or "all agents" to check a chart.
---
Review target: $ARGUMENTS (if empty, the newest three-phase plan).

1. Find the exact file name and tell every reviewer the same one.
2. Start these five agents in parallel, in one message: pd-timing-reviewer, dft-reviewer, schedule-risk-reviewer, customer-reviewer, chart-quality-checker. Give each the file name and anything specific the user asked. Don't tell them what you expect to find.
3. Merge their reports. Join duplicates and credit each finding to its reviewers. If reviewers disagree, show both views. Check any surprising number against the file before passing it on.
4. Report: one overall verdict line; the top 5 findings, most serious first, each with where it is, why it matters and the fix; a short list of the rest; then the questions for the team. Say if a reviewer failed or was skipped.

Change no files. Apply fixes only when the user then asks for them, and save those as a new version.
