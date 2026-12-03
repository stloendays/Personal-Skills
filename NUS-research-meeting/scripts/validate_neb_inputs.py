#!/usr/bin/env python3
"""Read-only structural preflight for a staged, fixed-cell VASP NEB band."""

import argparse
import sys
from pathlib import Path

import numpy as np
from ase.geometry import find_mic

from validate_vasp_run import parse_incar, read_poscar


def audit_band(run_dir: Path, overlap: float, tolerance: float) -> list[str]:
    tags = parse_incar(run_dir / "INCAR")
    images = int(tags.get("IMAGES", "0"))
    if images < 1:
        raise ValueError("INCAR must declare a positive IMAGES count")

    labels = [f"{i:02d}" for i in range(images + 2)]
    present = {path.name for path in run_dir.iterdir() if path.is_dir() and path.name.isdecimal()}
    if present != set(labels):
        missing = ", ".join(sorted(set(labels) - present)) or "none"
        extra = ", ".join(sorted(present - set(labels))) or "none"
        raise ValueError(f"image directories do not match IMAGES={images}: missing {missing}; extra {extra}")

    structures = [read_poscar(run_dir / label / "POSCAR") for label in labels]
    first = structures[0]
    if first.atom_count == 0:
        raise ValueError("00/POSCAR has no atoms")
    cell = np.asarray(first.cell)
    first_fractional = np.asarray(first.fractional)
    fixed = ~np.asarray(first.flags, dtype=bool)
    pair_i, pair_j = np.triu_indices(first.atom_count, 1)
    symbols = [symbol for symbol, n in zip(first.symbols, first.counts) for _ in range(n)]
    failures = []
    previous = None
    print(f"IMAGES={images} ({images + 2} structures); distances in Å; atom indices zero-based")
    for label, structure in zip(labels, structures):
        if (structure.symbols, structure.counts) != (first.symbols, first.counts):
            failures.append(f"{label}: element blocks or atom counts differ from 00")
            previous = None
            continue
        if not np.allclose(structure.cell, cell, atol=tolerance, rtol=0):
            failures.append(f"{label}: lattice differs from 00")
            previous = None
            continue
        if structure.flags != first.flags:
            failures.append(f"{label}: Selective Dynamics flags differ from 00")

        fractional = np.asarray(structure.fractional)
        displacement = fractional - first_fractional
        displacement -= np.rint(displacement)
        # VASP applies the flags in direct coordinates, including Cartesian POSCARs.
        fixed_dr = np.where(fixed, displacement, 0) @ cell
        max_fixed = float(np.max(np.linalg.norm(fixed_dr, axis=1)))
        if max_fixed > tolerance:
            failures.append(f"{label}: fixed-direction displacement {max_fixed:.6g} Å")

        positions = fractional @ cell
        nearest_report = "single atom"
        if pair_i.size:
            _, pair_distances = find_mic(positions[pair_i] - positions[pair_j], cell)
            pair = int(np.argmin(pair_distances))
            i, j = pair_i[pair], pair_j[pair]
            nearest = float(pair_distances[pair])
            contact = f"{symbols[i]}{i}–{symbols[j]}{j}"
            nearest_report = f"{contact} {nearest:.4f}"
            if nearest < overlap:
                failures.append(f"{label}: periodic contact {contact} = {nearest:.4f} Å < {overlap:g} Å")

        spacing = "—"
        if previous is not None:
            _, dr = find_mic(positions - previous, cell)
            spacing = f"{np.linalg.norm(dr):.4f}"
        print(f"{label}: nearest {nearest_report}; fixed displacement {max_fixed:.3g}; "
              f"distance from preceding image {spacing}")
        previous = positions
    return failures


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run_dir", type=Path, help="Directory with INCAR and numbered POSCAR folders")
    parser.add_argument("--overlap", type=float, default=0.9, help="Minimum periodic pair distance in Å")
    parser.add_argument("--tolerance", type=float, default=1e-6, help="Cell and fixed-motion tolerance in Å")
    args = parser.parse_args()
    if not np.isfinite([args.overlap, args.tolerance]).all() or min(args.overlap, args.tolerance) <= 0:
        parser.error("overlap and tolerance must be positive finite values")
    try:
        failures = audit_band(args.run_dir, args.overlap, args.tolerance)
    except (OSError, ValueError, IndexError) as error:
        failures = [str(error)]
    for failure in failures:
        print(f"FAIL: {failure}", file=sys.stderr)
    if failures:
        return 1
    print("PASS: structural preflight")
    return 0


if __name__ == "__main__":
    sys.exit(main())
