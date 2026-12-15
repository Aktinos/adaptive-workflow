"""Three-level estimate for equally refined grids or time steps (standard library)."""
import argparse
import json
import math


def estimate(coarse, medium, fine, ratio):
    """Assumes one leading error term and a fixed linear refinement ratio > 1."""
    if not all(math.isfinite(v) for v in (coarse, medium, fine, ratio)) or ratio <= 1:
        raise ValueError("Use finite results and a linear refinement ratio greater than one.")
    previous = medium - coarse
    latest = fine - medium
    if not math.isfinite(previous) or not math.isfinite(latest):
        raise ValueError("Differences overflowed. Rescale the quantity.")
    if previous == 0 or latest == 0:
        raise ValueError("Zero difference. The order cannot be estimated.")
    if (previous > 0) != (latest > 0):
        raise ValueError("Oscillating sequence. Do not use a monotone estimate.")
    if abs(previous) <= abs(latest):
        raise ValueError("Differences are not shrinking.")
    factor = previous / latest
    if not math.isfinite(factor) or factor <= 1:
        raise ValueError("Cannot resolve the ratio. Check input precision.")
    order = math.log(factor) / math.log(ratio)
    correction = latest / (factor - 1)
    limit = fine + correction
    if not math.isfinite(limit) or not math.isfinite(correction):
        raise ValueError("Estimate overflowed. Check the asymptotic assumption.")
    return {
        "observed_order": order,
        "signed_correction": correction,
        "extrapolated_estimate": limit,
        "estimated_absolute_error": abs(correction),
        "assumption": "Fixed linear refinement ratio and one dominant error term. Not a bound.",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("coarse", "medium", "fine"):
        parser.add_argument(arg, type=float)
    parser.add_argument("--ratio", required=True, type=float, help="Coarse/finer spacing, not element count")
    args = parser.parse_args()
    try:
        print(json.dumps(estimate(**vars(args)), allow_nan=False))
    except ValueError as exc:
        parser.error(str(exc))
