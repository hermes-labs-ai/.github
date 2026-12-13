# Evidence Review for Dify

Use Evidence Review after an evaluation step to check how much of the planned
test set was scored. The tool reports missing cases and, for equally weighted
pass/fail tests, the lowest and highest pass rates consistent with the results
you have.

1. Install Evidence Review in Dify 1.20.0 or later. The package requires normal
   Marketplace and Python package access at install time. The tool runs inside
   Dify with zero credentials and zero external network connections at runtime.
2. Add **Assess evaluation coverage** as a Tool node. Map the planned case
   count, scored case count, and the two evidence flags. Map the passing case
   count if you measured it.
3. Map `missing_cases` and `gaps` to a review branch or include them in the
   evaluation report. Route input errors according to your workflow policy.

For 100 planned cases, 80 scored cases, and 72 passes, coverage is 80% and
`pass_rate_bounds` runs from 72% to 92%. The interval accounts for the 20
unscored cases. Provide equally weighted pass/fail counts for this calculation.
Set either evidence flag to false when its value is unknown. Omit the passing
case count when unknown and the tool returns coverage and gaps alone.

The assessment depends on the supplied counts and flags. Check source evidence
and case selection before making an evaluation claim.

[Source](https://github.com/hermes-labs-ai/.github) · [Privacy](PRIVACY.md) ·
[Hermes Labs support](mailto:roli@hermes-labs.ai)
