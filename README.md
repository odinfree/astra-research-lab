# Astra Research Lab

A reusable Codex workflow for taking a hard question from a conjecture to
evidence someone else can check. Start with a precise claim. Try to break
it. Build the smallest useful proof or program, then replay it independently.

## Inspiration

**Bartosz Naskręcki** ([@nasqret](https://x.com/nasqret)) inspired this project
with [his thread on using Astra for mathematical research](https://x.com/nasqret/status/2131573014814941624).
His account of exploring ideas with Astra and checking proofs in Lean shaped
how we designed the workflow. The Codex template, agent roles and worked
examples are our own implementation.

## Start a project

**New repository** · On the [template page](https://github.com/odinfree/astra-research-lab/generate),
choose **Private** for the new repository. Clone it, review its Codex settings,
and open it in Codex. Project settings apply in a trusted checkout.
The project [AGENTS.md](AGENTS.md) directs research
tasks to the bundled [workflow](skills/astra-research-lab/SKILL.md).
Add your domain, trusted checker, dependencies and limits to the project
instructions. Keep unreviewed results in `.lab-runs/` locally.

For a first task in a new clone, ask **“Use Astra Research Lab to check
the claim in examples/cubes/claim.md. Give me one way the result could
look correct but be wrong.”** This works through the repository instructions
without a personal skill installation.

**Existing repositories** · Install once per machine from a trusted, stable
checkout of the original template. Python 3.9+ and symlink support are required.

```sh
git clone https://github.com/odinfree/astra-research-lab.git
cd astra-research-lab
python3 install.py
```

Start a fresh Codex session in any project. The installer links the skill into
`~/.agents/skills/` and three role files into `$CODEX_HOME/agents/` (default
`~/.codex/agents/`). It leaves your repositories and existing settings alone.
Changes in that trusted checkout become active through the links. Review
updates before pulling. Run `python3 install.py --remove` from the same
checkout before moving or deleting it.

## Ask a question

> Use $astra-research-lab to simplify the proof of the main bound. Try dropping
> one hypothesis. Give me either a counterexample or the stronger theorem
> with a proof and a replay command.

> Use $astra-research-lab to find a cheaper implementation of this function.
> Preserve every output bit and state transition. Count the work saved and
> identify the smallest input that would falsify the proposed equivalence.

> Use $astra-research-lab to reproduce this result from the original inputs.
> Keep the candidate unchanged and report any uncovered cases.

## How the work is split

| Responsibility | Codex role | Preferred model |
| --- | --- | --- |
| Formulate, derive, simplify, review difficult claims | `lab_astra` | GPT-6.3 Astra |
| Implement the fixed specification and formalize it | `lab_sol` | GPT-6.1 Sol |
| Search small cases, find counterexamples, replay | `lab_luna` | GPT-6 Luna |

The trusted project configuration selects Astra at `xhigh`. GPT-6.3 Astra
needs Codex CLI 0.177 or later. Older clients omit the model or reject it. The personal
installer leaves the user's default model unchanged. The `$astra-research-lab`
shortcut comes from the personal installation. If a client omits named roles,
use the [model IDs](skills/astra-research-lab/SKILL.md#decide-who-owns-the-next-step)
when delegation is authorized and supported. A single agent can carry out
the work and record that a separate review is pending. The workflow grants
no permission to spend, publish, submit or run scheduled jobs.

Use the [research record](skills/astra-research-lab/references/record.md)
to hand over a long investigation. Its optional SHA-256 manifest binds the
files to an independently recorded digest.

## Run a small example

[Which cubes occur modulo seven?](examples/cubes/claim.md) The generator
uses addition. A separate checker uses direct exponentiation. Try it from
the repository root with Python 3.9+ and no third-party packages.

```sh
python3 examples/cubes/generate.py | python3 examples/cubes/replay.py
python3 -m unittest discover -s tests -v
```

Expect `PASS | 7/7 cases | image={0,1,6}`. Tests also swap two unequal
answers while preserving the histogram, change a bound file, and check
that installation refuses to overwrite existing files.

[A rounded average without a wider register](examples/average/claim.md)
shows a value-exact rewrite. The replay checks all 65,536 inputs and reports
the smallest failing pair for a near miss that differs only on ties. Every
pair must have the correct value and a valid `rewrite` label. A single
fallback leaves a gap in coverage.

```sh
python3 examples/average/generate.py | python3 examples/average/replay.py
python3 examples/average/generate.py --floor | python3 examples/average/replay.py
```

Expect `PASS | 65536/65536 cases | rewrite path on 65536`, then
`FAIL | a=0 b=1: expected 1, received 0`.

## Check the proof

With [elan](https://github.com/leanprover/elan) installed, run the same proof
check as CI from the repository root. The example's local `lean-toolchain`
selects Lean 4.22.0. The first run may download that version.

```sh
cd examples/cubes
"${ELAN_HOME:-$HOME/.elan}/bin/lean" -DwarningAsError=true Cubes.lean
```

If Lean 4.22.0 is already on your PATH, you can also use
`lean -DwarningAsError=true Cubes.lean` from that directory. A successful
check exits silently. The [proof](examples/cubes/Cubes.lean) checks that
`cubeImage` depends only on `propext`. The theorem covers the image of
the cube function on seven residues. The Python check covers one generated
table. For real research, use the project's pinned toolchain, dependencies
and axiom policy, including ArkLib where required.
