"""Ideal fresh feed per tonne of pure product at a specified selectivity.

Example: python feed_bound.py --mass-ratio 1.64 --selectivity 0.66 --feed-limit 2.26
Use the positive stoichiometric mass ratio (feed coefficient * feed molar mass)
divided by (product coefficient * product molar mass). Selectivity is a fraction
of converted limiting feed forming the target, normalized for stoichiometry.
The comparison assumes full recycle of unconverted feed and perfect recovery.
"""
import argparse
import json
import math


def assess(mass_ratio, selectivity, feed_limit):
    if not all(math.isfinite(v) and v > 0 for v in (mass_ratio, selectivity, feed_limit)):
        raise ValueError("Mass ratio, selectivity and feed limit must be positive finite numbers")
    if selectivity > 1:
        raise ValueError("Use a fraction such as 0.66 for 66% selectivity")
    floor = mass_ratio / selectivity
    minimum = mass_ratio / feed_limit
    if not math.isfinite(floor) or not math.isfinite(minimum):
        raise ValueError("Inputs exceed the numeric range")
    if mass_ratio > feed_limit:
        status = "below_stoichiometric_floor"
    elif floor > feed_limit and not math.isclose(floor, feed_limit, rel_tol=1e-12):
        status = "above_limit_at_this_selectivity"
    else:
        status = "not_ruled_out_by_ideal_bound"
    return {
        "status": status,
        "ideal_min_feed_t_per_t_pure_product": floor,
        "feed_limit_t_per_t_pure_product": feed_limit,
        "floor_minus_limit_t_per_t": floor - feed_limit,
        "minimum_selectivity_fraction": minimum,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mass-ratio", type=float, required=True, help="stoichiometric t feed/t product")
    parser.add_argument("--selectivity", type=float, required=True, help="fraction in (0, 1]")
    parser.add_argument("--feed-limit", type=float, required=True, help="maximum t pure feed/t pure product")
    args = parser.parse_args()
    try:
        result = assess(args.mass_ratio, args.selectivity, args.feed_limit)
    except ValueError as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
