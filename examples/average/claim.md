# Rounded average without a wider register

For all integers a and b from 0 through 255 inclusive, the rewrite
`(a | b) - ((a ^ b) >> 1)` returns exactly `(a + b + 1) // 2`, the average
rounded half up. The reference needs nine bits for the sum. The rewrite
stays within eight. The witness is a JSON object with the path each input
took and the 65,536 results in row-major order.

## Challenge

The near miss `(a & b) + ((a ^ b) >> 1)` rounds half down. It agrees with
the reference on every pair with an even sum, so a sample of even sums
passes. The smallest falsifier is a=0, b=1. The replay enumerates the whole
domain and reports the first difference.

A second way to look correct and be wrong: a rewrite guarded by a runtime
check that falls back to the reference. Its outputs match on every input
even when the new path never executes. The replay requires a `rewrite` label
for every pair. Even one `fallback` leaves the rewrite unchecked on that
input. Unknown labels fail at the first affected pair.

## Scope

The replay checks the reported labels and values. A table alone cannot
authenticate how it was produced. Rerun the reviewed generator for a fresh
check. This is an exhaustive check of one function on a finite domain. It says
nothing about speed. A count of operations is a prediction. Time measured
on the target machine is a separate result with its own instrument.
