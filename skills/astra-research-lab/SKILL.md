---
name: astra-research-lab
description: Use for hard mathematical research, proof simplification, exact algorithm discovery, bounded counterexample searches and independent reproduction of research claims. Trigger on Astra Research Lab or a request for this research workflow. Skip routine edits and general questions about models.
---

# Astra Research Lab

Work from a precise question to the smallest result another person can check.
Start at the phase the user requested. For review, leave the candidate untouched.
For a short task, keep the record in the reply. For a long task, use the
[research record](references/record.md) in an authorized workspace. Resume by
rechecking the claim, input identities and last verified step.

## Decide who owns the next step

Follow the user's project and host rules. Where Mission Command applies, read
the installed canonical skill first and use its closeout procedure. Keep one
owner per phase. Use the current agent for work it can perform directly.

| Phase | Preferred role | Model | Deliverable |
| --- | --- | --- | --- |
| Discovery or difficult review | lab_astra | gpt-6.3-astra | Precise claim, derivation, falsifier |
| Implementation or formalization | lab_sol | gpt-6.1-sol | Fixed candidate, source and run instructions |
| Bounded search or routine replay | lab_luna | gpt-6-luna | Coverage, discrepancies, minimal witness |

Only delegate when authorized. Use the named role if available, otherwise
specify its model explicitly. For a model override, use a fresh context
(`fork_turns="none"` where supported). Provide the exact question, allowed
paths, inputs, budget, stop condition and required evidence. Reserve verification
for a separate attempt by someone who did not produce the candidate. Never
silently upgrade to a costlier model. If working alone, describe the check you
ran and keep independent review pending.

## Investigate

1. Write the quantifiers, domain, edge cases, allowed assumptions and exact
   output. Pin the baseline, input versions, success test and a concrete way
   the idea could fail. Respect time, compute and write limits.
2. Try the cheapest decisive counterexample. Check boundaries, degeneracies
   and a deliberately broken variant. For enumeration, specify the complete
   domain and account for every case. A sample supports only the cases tested.
3. Derive the result. Try to remove an assumption or simplify a proof step.
   Record a possible generalization separately with its own test. Keep prior
   work and novelty claims distinct. For a paper, map each implemented step to
   its definitions and flag any unstated assumptions.
4. For a value-exact optimization, identify what can change on each call.
   Prove equivalence under the actual machine semantics, including rounding,
   ties and state updates. Use the unchanged reference for differential tests.
   Separate counts, predicted savings and measured performance.
5. Implement the smallest witness or proof in scope. Preserve the candidate,
   original statement, inputs, tool versions, exact commands and output.
   For a multi-file handoff, use the optional [file manifest](references/record.md#bind-the-files)
   to detect changes between production and replay.

## Verify and report

- Use the project's trusted checker. For Lean 4, use the project's pinned
  toolchain and libraries, including ArkLib where required. Check the actual
  theorem type and `#print axioms` output. Reject admitted steps, placeholders
  and unapproved axioms. Establish that the formal statement matches the
  original question. If the required checker cannot run, state what remains.
- Give a fresh verifier the original claim, fixed inputs, artifact and acceptance
  criteria. Have them derive an independent expectation or use the trusted
  checker in a clean workspace. Compare actual results and run a negative
  control. Treat a mismatch or missing case as unresolved until explained.
- Report the exact scope, result, evidence path, reproduction command,
  coverage, checking method, independence and remaining gap. Separate
  conjectures, bounded results and formal proofs. A successful replay says
  nothing about novelty. Never promote a result beyond the evidence.
