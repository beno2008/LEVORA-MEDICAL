# Phase 1 Academic Quality Hardening — Change Log

## Changed
- Added explicit university-level academic quality rules to the existing MCQ prompt.
- Added cognitive blueprints covering Recall, Conceptual Understanding, Application, Analysis/Relationships, and Scientific Reasoning.
- Added internal difficulty rubric: Easy, Medium, Hard, Expert.
- Mapped existing Levora modes to the rubric without changing UI or saved data.
- Added stronger distractor requirements and anti-answer-clue rules.
- Added grounded scenario/clinical-style guidance.
- Added cross-batch anti-repetition context using recent generated stems.
- Required explanations for the correct answer and for each incorrect option.
- Reject generated questions with missing `ex` or `mx` explanations.
- Tightened the standalone JSON schema to exactly four options and valid answer indexes, with a maximum batch size of five.
- Bumped PWA cache name to `levora-v3-3` so installed clients can receive this release cleanly.

## Not changed
- No data-model/schema change (still Levora data v3).
- No new quiz type.
- No Advanced Quiz System.
- No change to XP calculations or reward keys.
- No change to scoring, saved quiz history, Boss history, achievements, lecture IDs, archives, backup/import/export, or navigation.
- No API key added to any frontend/public file.
