export async function main(
  planned: number,
  scored: number,
  passed: number,
  target_percent: number,
) {
  if (
    ![planned, scored, passed].every(Number.isSafeInteger) ||
    planned < 1 || planned > 100_000 ||
    passed < 0 || passed > scored || scored > planned
  ) {
    throw new Error("Use whole counts with 0 ≤ passed ≤ scored ≤ planned ≤ 100,000 and at least one planned case.");
  }

  if (!Number.isSafeInteger(target_percent) || target_percent < 1 || target_percent > 100) {
    throw new Error("Use a whole target percentage from 1 to 100.");
  }

  const missing_cases = planned - scored;
  const maximum_passes = passed + missing_cases;
  const required_passes = Math.ceil((planned * target_percent) / 100);
  let decision = "unresolved";

  if (passed >= required_passes) {
    decision = "target_met";
  } else if (maximum_passes < required_passes) {
    decision = "target_missed";
  }

  return {
    decision,
    target_percent,
    coverage: scored / planned,
    missing_cases,
    pass_rate_bounds: { minimum: passed / planned, maximum: maximum_passes / planned },
    required_missing_passes: Math.max(0, required_passes - passed),
  };
}
