# Cubes modulo seven

For each integer x from 0 through 6 inclusive, return the least nonnegative
residue of x³ modulo 7. The set of outputs must be exactly {0, 1, 6}.
The witness is a JSON list of seven integers indexed by x.

## Discovery

Successive cubes differ by 3x² + 3x + 1. The differences themselves increase
by 6x + 6, whose increment is always 6. Start the three registers at 0, 1 and
6 and update all three together modulo 7. This gives an addition-only generator.

## Challenge

Switching to in-place updates in the wrong order could substitute the next
difference one step early. A checker that uses the same recurrence could miss
the bug. The replay script computes each cube directly and checks the whole
ordered witness. Swapping two distinct residues preserves the histogram but
must fail replay.

## Scope

The Lean statement checks membership for every input in the finite domain
and three witnesses for surjectivity onto the stated set. It does not model
the Python code. The replay checks that implementation's concrete output.
A natural follow-up is to prove the recurrence correct for arbitrary moduli.
That is a separate claim.
