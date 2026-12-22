# LEVORA MEDICAL — Academic Question Quality Contract

Release: Phase 1 academic-quality hardening — 22 Dec 2026

This release strengthens the existing question-generation system only. It does not add the Advanced Quiz System, does not change the Levora persistent data model, and does not replace the existing quiz engine.

## Core academic requirements enforced in the generator prompt

Every generated set is instructed to assess an appropriate mixture of:

1. Knowledge / Recall
2. Conceptual Understanding
3. Application
4. Analysis / Relationships
5. Scientific Reasoning / Critical Thinking

Questions must be grounded only in the lecture excerpt sent by Levora. The generator is explicitly prohibited from introducing unsupported scientific, clinical, diagnostic, treatment, formula, numerical, or factual content.

Distractors must be plausible, relevant, similar in specificity/type to the correct answer, and based on concepts or misconceptions supportable from the lecture excerpt. Obvious joke answers, irrelevant options, "all of the above", and "none of the above" are prohibited.

Application and clinical-style scenarios are allowed only when they can be solved completely from the uploaded lecture content. If the excerpt does not support a clinical scenario, the model is instructed to use a non-clinical application instead.

Hard and Expert difficulty must come from reasoning, comparison, integration, prediction, interpretation, or application—not confusing wording, obscure trivia, or unsupported external knowledge.

Each MCQ must have exactly four distinct options and exactly one unambiguously correct answer.

The `ex` field explains why the correct answer is correct, in Arabic while preserving useful English scientific terminology. The `mx` field must explain why each of the three incorrect option texts is wrong or misleading. Option letters must not be used in explanations because Levora shuffles options after generation.

## Cognitive blueprint

Before generation, Levora creates a cognitive blueprint for the whole requested question count. For quizzes of 5+ questions, all five cognitive domains are represented. The weight shifts with difficulty while maintaining breadth.

- Easy: basic understanding and direct recall; meaningful distractors remain required.
- Medium: conceptual understanding and simple application.
- Hard: multi-step reasoning, comparison, integration and application.
- Expert: deep analysis, integration of multiple supported concepts and demanding scientific reasoning.

## Existing-mode mapping (no UI/data-model change)

The current Levora interface is preserved. Academic difficulty is mapped internally as follows:

- Mini Quiz -> Medium
- Review Quest -> Medium
- Hard Mode -> Hard
- Boss Normal -> Medium
- Boss Hard -> Hard
- Boss Legendary -> Expert

The Easy profile is included in the shared quality contract for forward compatibility, but no new Easy control or Phase 2 quiz type is exposed in this release.

## Anti-repetition behavior

Within the same generated quiz, recent question stems are supplied back to the model as "already used" stems. The prompt explicitly forbids testing the same underlying fact or learning objective again even with different wording. The existing exact-stem deduplication remains in place as an additional structural guard.

## Validation hardening

The existing response normalizer now also requires non-empty `ex` and `mx` fields. Questions with missing explanations are rejected before they can enter the quiz.

The standalone backend structured-output schema now enforces:

- 1–5 questions per batch
- exactly four options
- option strings cannot be empty
- answer index must be 0–3
- question and explanation fields must be non-empty

The frontend still requires the exact full requested quiz count before starting a quiz. Failed generation creates no fake quiz and awards no XP.
