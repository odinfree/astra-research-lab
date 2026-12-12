# Research record

Use one record per claim. Keep confidential artifacts in approved local storage.
Record only the fields relevant to this task.

| Field | Record |
| --- | --- |
| Claim | Exact statement, quantifiers, domain, exclusions and reference |
| Owner and scope | Current phase, owner, permitted changes, budget, stop condition |
| Inputs | Source revision, data identity, toolchain and dependency pins |
| Model | Requested model and the model that served each phase |
| Challenge | Smallest falsifier, stress case, negative control |
| Derivation | Key invariant, proof steps, limitations and unresolved obligations |
| Candidate | Frozen artifacts, version, command, exit status and output |
| Coverage | Domain size, unique cases, missing, duplicates, failures, unresolved |
| Verification | Checker, proof type and axioms when applicable, exact replay command |
| Path evidence | Counter, probe or trace showing the candidate path executed |
| Instrument | Calibration reference, pass range fixed beforehand, result, units |
| Thresholds | Keep, drop and repeat values written before the measurement |
| Independence | Who produced the candidate, who replayed it, shared dependencies |
| Decision | What is established, what failed, what remains open |
| Follow-up | Possible simplification or stronger claim and its own test |
| Resume | Last verified checkpoint and exactly one next action |

## Bind the files

From the project root, point `LAB` at the skill directory. Use a new manifest
for each candidate. Include the original statement, reference, inputs,
candidate and checker when available.

```sh
python3 "$LAB/scripts/manifest.py" freeze run.json claim.md input.csv candidate.py check.py
python3 "$LAB/scripts/manifest.py" check run.json --sha256 "$EXPECTED_DIGEST"
```

Record the printed manifest digest separately with the handoff. Set
`EXPECTED_DIGEST` from that record for replay. Match it before running
reviewed commands. Hashes detect file changes
against a trusted digest. They establish neither correctness nor authorship.

Without a trusted digest, `check` requires `--unbound` and prints
`check UNBOUND`. That mode detects a changed file. It cannot detect a manifest
rewritten together with the files.
