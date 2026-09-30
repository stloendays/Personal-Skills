#!/usr/bin/env python3
"""Validate scientific acceptance gates for a VASP run.

The parser intentionally uses only the Python standard library so it can run on
Windows or Vanda without installing ASE. It is strict about the final evaluated
geometry: an earlier EDIFF marker does not validate a later unfinished ionic
configuration.
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable


FLOAT_RE = re.compile(r"[-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[Ee][-+]?\d+)?")


@dataclass
class Poscar:
    path: Path
    symbols: list[str]
    counts: list[int]
    cell: list[list[float]]
    fractional: list[list[float]]
    flags: list[tuple[bool, bool, bool]]
    coordinate_mode: str

    @property
    def atom_count(self) -> int:
        return len(self.fractional)

    @property
    def free_indices(self) -> list[int]:
        return [i for i, flag in enumerate(self.flags) if any(flag)]

    @property
    def fixed_indices(self) -> list[int]:
        return [i for i, flag in enumerate(self.flags) if not any(flag)]

    @property
    def has_mixed_flags(self) -> bool:
        return any(any(flag) and not all(flag) for flag in self.flags)


def determinant(m: list[list[float]]) -> float:
    return (
        m[0][0] * (m[1][1] * m[2][2] - m[1][2] * m[2][1])
        - m[0][1] * (m[1][0] * m[2][2] - m[1][2] * m[2][0])
        + m[0][2] * (m[1][0] * m[2][1] - m[1][1] * m[2][0])
    )


def inverse3(m: list[list[float]]) -> list[list[float]]:
    det = determinant(m)
    if abs(det) < 1.0e-14:
        raise ValueError("singular POSCAR cell")
    return [
        [
            (m[1][1] * m[2][2] - m[1][2] * m[2][1]) / det,
            (m[0][2] * m[2][1] - m[0][1] * m[2][2]) / det,
            (m[0][1] * m[1][2] - m[0][2] * m[1][1]) / det,
        ],
        [
            (m[1][2] * m[2][0] - m[1][0] * m[2][2]) / det,
            (m[0][0] * m[2][2] - m[0][2] * m[2][0]) / det,
            (m[0][2] * m[1][0] - m[0][0] * m[1][2]) / det,
        ],
        [
            (m[1][0] * m[2][1] - m[1][1] * m[2][0]) / det,
            (m[0][1] * m[2][0] - m[0][0] * m[2][1]) / det,
            (m[0][0] * m[1][1] - m[0][1] * m[1][0]) / det,
        ],
    ]


def row_times_matrix(v: Iterable[float], m: list[list[float]]) -> list[float]:
    x = list(v)
    return [sum(x[i] * m[i][j] for i in range(3)) for j in range(3)]


def norm(v: Iterable[float]) -> float:
    return math.sqrt(sum(x * x for x in v))


def parse_floats(text: str) -> list[float]:
    return [float(token) for token in FLOAT_RE.findall(text)]


def read_poscar(path: Path) -> Poscar:
    raw_lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    lines = [line.strip() for line in raw_lines if line.strip()]
    if len(lines) < 8:
        raise ValueError(f"{path}: too few POSCAR lines")

    scales = parse_floats(lines[1])
    if len(scales) not in (1, 3):
        raise ValueError(f"{path}: POSCAR scale line must contain one or three numbers")
    raw_cell = [parse_floats(lines[i])[:3] for i in range(2, 5)]
    if any(len(row) != 3 for row in raw_cell):
        raise ValueError(f"{path}: invalid lattice vectors")

    if len(scales) == 1:
        scale = scales[0]
        if scale == 0:
            raise ValueError(f"{path}: zero POSCAR scale")
        if scale < 0:
            raw_volume = abs(determinant(raw_cell))
            if raw_volume == 0:
                raise ValueError(f"{path}: zero cell volume")
            effective = (abs(scale) / raw_volume) ** (1.0 / 3.0)
        else:
            effective = scale
        component_scale = [effective, effective, effective]
    else:
        if any(value <= 0 for value in scales):
            raise ValueError(f"{path}: three POSCAR scale factors must be positive")
        component_scale = scales

    cell = [
        [raw_cell[i][j] * component_scale[j] for j in range(3)]
        for i in range(3)
    ]

    header_tokens = lines[5].split()
    if all(re.fullmatch(r"\d+", token) for token in header_tokens):
        symbols = [f"X{i + 1}" for i in range(len(header_tokens))]
        counts = [int(token) for token in header_tokens]
        cursor = 6
    else:
        symbols = header_tokens
        count_tokens = lines[6].split()
        if not count_tokens or not all(re.fullmatch(r"\d+", token) for token in count_tokens):
            raise ValueError(f"{path}: invalid atom-count line")
        counts = [int(token) for token in count_tokens]
        if len(symbols) != len(counts):
            raise ValueError(f"{path}: element/count length mismatch")
        cursor = 7

    selective = lines[cursor].lower().startswith("s")
    if selective:
        cursor += 1
    mode = lines[cursor].lower()
    direct = mode.startswith("d")
    cartesian = mode.startswith("c") or mode.startswith("k")
    if not direct and not cartesian:
        raise ValueError(f"{path}: unsupported coordinate mode {lines[cursor]!r}")
    cursor += 1

    atom_count = sum(counts)
    if len(lines) < cursor + atom_count:
        raise ValueError(f"{path}: expected {atom_count} coordinate lines")

    inverse_cell = inverse3(cell)
    fractional: list[list[float]] = []
    flags: list[tuple[bool, bool, bool]] = []
    for atom in range(atom_count):
        tokens = lines[cursor + atom].split()
        if len(tokens) < 3:
            raise ValueError(f"{path}: invalid coordinate line for atom {atom + 1}")
        values = [float(token) for token in tokens[:3]]
        if direct:
            fractional.append(values)
        else:
            cart = [values[j] * component_scale[j] for j in range(3)]
            fractional.append(row_times_matrix(cart, inverse_cell))
        if selective:
            if len(tokens) < 6:
                raise ValueError(f"{path}: missing Selective Dynamics flags for atom {atom + 1}")
            flags.append(tuple(token.upper().startswith("T") for token in tokens[3:6]))
        else:
            flags.append((True, True, True))

    return Poscar(path, symbols, counts, cell, fractional, flags, "Direct" if direct else "Cartesian")


def parse_incar(path: Path) -> dict[str, str]:
    tags: dict[str, str] = {}
    for original in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = re.split(r"[!#]", original, maxsplit=1)[0]
        for segment in line.split(";"):
            if "=" not in segment:
                continue
            key, value = segment.split("=", 1)
            tags[key.strip().upper()] = value.strip()
    return tags


def incar_int(tags: dict[str, str], key: str) -> int | None:
    value = tags.get(key)
    if value is None:
        return None
    try:
        return int(float(value.split()[0]))
    except ValueError:
        return None


def incar_float(tags: dict[str, str], key: str) -> float | None:
    value = tags.get(key)
    if value is None:
        return None
    try:
        return float(value.split()[0].replace("D", "E").replace("d", "e"))
    except ValueError:
        return None


def is_false(value: str | None) -> bool:
    if value is None:
        return False
    return value.strip().upper().replace(".", "") in {"F", "FALSE", "0"}


def numeric_force_line(line: str) -> list[float] | None:
    tokens = line.split()
    if len(tokens) < 6:
        return None
    try:
        values = [float(token) for token in tokens[:6]]
    except ValueError:
        return None
    return values


def parse_outcar(path: Path) -> dict[str, object]:
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    force_blocks: list[dict[str, object]] = []
    for index, line in enumerate(lines):
        if "TOTAL-FORCE (eV/Angst)" not in line:
            continue
        forces: list[list[float]] = []
        cursor = index + 1
        while cursor < len(lines) and numeric_force_line(lines[cursor]) is None:
            cursor += 1
        while cursor < len(lines):
            values = numeric_force_line(lines[cursor])
            if values is None:
                break
            forces.append(values[3:6])
            cursor += 1
        force_blocks.append({"header": index, "end": cursor, "forces": forces})

    ediff_positions = [
        i for i, line in enumerate(lines) if "aborting loop because EDIFF is reached" in line
    ]
    iteration_positions = [
        i
        for i, line in enumerate(lines)
        if re.search(r"Iteration\s+\d+\(\s*\d+\s*\)", line)
    ]
    toten_values: list[float] = []
    for line in lines:
        match = re.search(r"free\s+energy\s+TOTEN\s*=\s*([-+0-9.Ee]+)", line)
        if match:
            toten_values.append(float(match.group(1)))

    final_force_scf = False
    trailing_electronic_segment = False
    if force_blocks:
        final_header = int(force_blocks[-1]["header"])
        previous_header = int(force_blocks[-2]["header"]) if len(force_blocks) > 1 else -1
        final_force_scf = any(previous_header < position < final_header for position in ediff_positions)
        trailing_electronic_segment = any(position > final_header for position in iteration_positions)

    fatal_patterns = {
        "VERY BAD NEWS": r"VERY BAD NEWS",
        "ZBRENT fatal": r"ZBRENT:\s*fatal error",
        "BRMIX serious": r"BRMIX:\s*very serious problems",
        "EDDDAV eigensolver": r"EDDDAV:.*ZHEGV.*failed",
        "MPI abort": r"MPI_ABORT|MPI_Abort",
        "segmentation fault": r"segmentation fault",
        "NaN": r"(?<![A-Za-z])NaN(?![A-Za-z])",
    }
    joined = "\n".join(lines)
    fatal = [name for name, pattern in fatal_patterns.items() if re.search(pattern, joined, re.I)]

    version = None
    titles: list[str] = []
    for line in lines:
        if version is None:
            match = re.search(r"\bvasp\.(\S+)", line, re.I)
            if match:
                version = match.group(0)
        if "TITEL" in line and "=" in line:
            title = line.split("=", 1)[1].strip()
            if title not in titles:
                titles.append(title)

    return {
        "line_count": len(lines),
        "force_blocks": force_blocks,
        "ediff_positions": ediff_positions,
        "iteration_positions": iteration_positions,
        "final_force_scf": final_force_scf,
        "trailing_electronic_segment": trailing_electronic_segment,
        "toten": toten_values[-1] if toten_values else None,
        "timing_footer": "General timing and accounting informations" in joined
        and "Total CPU time used" in joined,
        "fatal_markers": fatal,
        "version": version,
        "paw_titles": titles,
    }


def compare_structures(base: Poscar, other: Poscar) -> dict[str, float | int | bool]:
    if base.atom_count != other.atom_count:
        raise ValueError(
            f"atom-count mismatch: {base.path} has {base.atom_count}, "
            f"{other.path} has {other.atom_count}"
        )
    cell_delta = max(
        abs(base.cell[i][j] - other.cell[i][j]) for i in range(3) for j in range(3)
    )
    displacements: list[float] = []
    for first, second in zip(base.fractional, other.fractional):
        delta = [second[i] - first[i] for i in range(3)]
        delta = [value - round(value) for value in delta]
        displacements.append(norm(row_times_matrix(delta, base.cell)))
    free = [displacements[i] for i in base.free_indices]
    fixed = [displacements[i] for i in base.fixed_indices]
    return {
        "atom_count": base.atom_count,
        "cell_max_abs_delta_A": cell_delta,
        "max_all_A": max(displacements, default=0.0),
        "max_free_A": max(free, default=0.0),
        "rms_free_A": math.sqrt(sum(value * value for value in free) / len(free)) if free else 0.0,
        "max_fixed_A": max(fixed, default=0.0),
        "mixed_selective_flags": base.has_mixed_flags,
    }


def parse_pbs_record(path: Path) -> dict[str, object]:
    text = path.read_text(encoding="utf-8", errors="replace")
    result: dict[str, object] = {}
    patterns = {
        "exit_status": r"Exit_status\s*=\s*(-?\d+)",
        "cput": r"resources_used\.cput\s*=\s*([0-9:]+)",
        "walltime": r"resources_used\.walltime\s*=\s*([0-9:]+)",
        "memory": r"resources_used\.mem\s*=\s*(\S+)",
        "job_state": r"job_state\s*=\s*(\S+)",
    }
    for key, pattern in patterns.items():
        matches = re.findall(pattern, text)
        if matches:
            result[key] = int(matches[-1]) if key == "exit_status" else matches[-1]
    return result


def last_oszicar_electronic_line(path: Path) -> str | None:
    if not path.exists():
        return None
    result = None
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        if re.match(r"\s*(DAV|RMM):", line):
            result = line.strip()
    return result


def classify(failures: list[str], metrics: dict[str, object], tags: dict[str, str]) -> str:
    invalid_prefixes = (
        "missing",
        "fatal",
        "incomplete final force",
        "trailing unfinished",
        "VASP timing footer",
        "PBS Exit_status",
    )
    if any(failure.startswith(invalid_prefixes) for failure in failures):
        return "INVALID_RUN"
    if any("SCF" in failure or "movement" in failure or "fixed" in failure for failure in failures):
        return "DIAGNOSTIC_ONLY"
    if failures:
        return "VALID_CHECKPOINT"
    static = incar_int(tags, "NSW") == 0 and incar_int(tags, "IBRION") == -1
    if static and is_false(tags.get("LREAL")):
        return "VALID_FINAL_ENERGY"
    if metrics.get("force_pass") is True:
        return "VALID_RELAXED_GEOMETRY"
    return "VALID_CHECKPOINT"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run_dir", type=Path, help="Directory containing VASP input/output files")
    parser.add_argument("--reference-poscar", type=Path, help="Earlier POSCAR for accumulated displacement audit")
    parser.add_argument("--pbs-record", type=Path, help="Saved qstat -xf text containing Exit_status and usage")
    parser.add_argument("--force-threshold", type=float, help="Maximum allowed force in eV/Angstrom; defaults to abs(EDIFFG) when EDIFFG < 0")
    parser.add_argument("--movement", choices=("ignore", "required", "forbidden"), default="ignore")
    parser.add_argument("--movement-tolerance", type=float, default=1.0e-6, help="Movement/fixed-atom tolerance in Angstrom")
    parser.add_argument("--require-static", action="store_true", help="Require IBRION=-1 and NSW=0")
    parser.add_argument("--require-lreal-false", action="store_true", help="Require LREAL=.FALSE.")
    parser.add_argument("--require-timing", action="store_true", help="Require the complete VASP timing footer")
    parser.add_argument("--json", action="store_true", help="Emit machine-readable JSON")
    return parser


def main() -> int:
    args = build_parser().parse_args()
    run_dir = args.run_dir.resolve()
    required = {name: run_dir / name for name in ("POSCAR", "CONTCAR", "INCAR", "OUTCAR")}
    missing = [name for name, path in required.items() if not path.is_file()]
    if missing:
        result = {
            "status": "INVALID_RUN",
            "overall_pass": False,
            "failures": [f"missing required file: {name}" for name in missing],
            "warnings": [],
            "metrics": {},
        }
        print(json.dumps(result, ensure_ascii=False, indent=2) if args.json else "\n".join(result["failures"]))
        return 1

    try:
        poscar = read_poscar(required["POSCAR"])
        contcar = read_poscar(required["CONTCAR"])
        tags = parse_incar(required["INCAR"])
        outcar = parse_outcar(required["OUTCAR"])
        movement = compare_structures(poscar, contcar)
    except Exception as exc:  # strict audit: surface parsing failures clearly
        result = {
            "status": "INVALID_RUN",
            "overall_pass": False,
            "failures": [f"parser failure: {exc}"],
            "warnings": [],
            "metrics": {},
        }
        print(json.dumps(result, ensure_ascii=False, indent=2) if args.json else result["failures"][0])
        return 2

    failures: list[str] = []
    warnings: list[str] = []
    passes: list[str] = []

    force_blocks = outcar["force_blocks"]
    final_forces = force_blocks[-1]["forces"] if force_blocks else []
    if len(final_forces) != poscar.atom_count:
        failures.append(
            f"incomplete final force block: parsed {len(final_forces)} of {poscar.atom_count} atoms"
        )
    else:
        passes.append(f"complete final force block: {len(final_forces)} atoms")

    if outcar["final_force_scf"]:
        passes.append("final evaluated geometry reached EDIFF")
    else:
        failures.append("final evaluated geometry SCF did not reach EDIFF")

    if outcar["trailing_electronic_segment"]:
        failures.append("trailing unfinished electronic segment exists after the final force block")
    else:
        passes.append("no later unfinished electronic segment detected")

    fatal = list(outcar["fatal_markers"])
    if fatal:
        failures.append("fatal VASP marker(s): " + ", ".join(fatal))
    else:
        passes.append("no configured fatal VASP markers detected")

    if outcar["timing_footer"]:
        passes.append("complete VASP timing footer present")
    elif args.require_timing:
        failures.append("VASP timing footer is missing")
    else:
        warnings.append("VASP timing footer is missing or was not parsed")

    free_indices = poscar.free_indices
    fixed_indices = poscar.fixed_indices
    metrics: dict[str, object] = {
        "atom_count": poscar.atom_count,
        "free_atom_count": len(free_indices),
        "fixed_atom_count": len(fixed_indices),
        "toten_eV": outcar["toten"],
        "vasp_version": outcar["version"],
        "paw_titles": outcar["paw_titles"],
        "input_to_contcar": movement,
        "last_oszicar_electronic_line": last_oszicar_electronic_line(run_dir / "OSZICAR"),
    }

    threshold = args.force_threshold
    if threshold is None:
        ediffg = incar_float(tags, "EDIFFG")
        if ediffg is not None and ediffg < 0:
            threshold = abs(ediffg)
    metrics["force_threshold_eV_per_A"] = threshold

    if len(final_forces) == poscar.atom_count and free_indices:
        free_norms = [norm(final_forces[i]) for i in free_indices]
        max_position = max(range(len(free_norms)), key=free_norms.__getitem__)
        max_force = free_norms[max_position]
        max_atom = free_indices[max_position] + 1
        rms_force = math.sqrt(sum(value * value for value in free_norms) / len(free_norms))
        metrics.update(
            {
                "max_allowed_force_eV_per_A": max_force,
                "rms_allowed_force_eV_per_A": rms_force,
                "max_force_atom_1_based": max_atom,
            }
        )
        if threshold is None:
            metrics["force_pass"] = None
            warnings.append("no force threshold supplied and no negative EDIFFG parsed")
        elif max_force <= threshold:
            metrics["force_pass"] = True
            passes.append(f"maximum allowed force {max_force:.9f} <= {threshold:.9f} eV/Angstrom")
        else:
            metrics["force_pass"] = False
            failures.append(f"maximum allowed force {max_force:.9f} > {threshold:.9f} eV/Angstrom")
    elif not free_indices:
        metrics["force_pass"] = None
        warnings.append("POSCAR contains no movable atoms")

    if poscar.has_mixed_flags:
        warnings.append("mixed Selective Dynamics flags detected; validator uses the full force norm for any partially free atom")

    if movement["max_fixed_A"] <= args.movement_tolerance:
        passes.append(f"fixed atoms preserved within {args.movement_tolerance:g} Angstrom")
    else:
        failures.append(
            f"fixed-atom movement {movement['max_fixed_A']:.9g} > {args.movement_tolerance:g} Angstrom"
        )

    if args.movement == "required":
        if movement["max_free_A"] > args.movement_tolerance:
            passes.append("saved free-atom movement is present")
        else:
            failures.append("required saved movement is absent")
    elif args.movement == "forbidden":
        if movement["max_all_A"] <= args.movement_tolerance:
            passes.append("static input/output geometry is unchanged within tolerance")
        else:
            failures.append(
                f"forbidden movement detected: {movement['max_all_A']:.9g} Angstrom"
            )

    if movement["cell_max_abs_delta_A"] > args.movement_tolerance:
        warnings.append(
            f"cell changed by up to {movement['cell_max_abs_delta_A']:.9g} Angstrom; displacement uses the input cell"
        )

    if args.require_static:
        ibrion = incar_int(tags, "IBRION")
        nsw = incar_int(tags, "NSW")
        if ibrion == -1 and nsw == 0:
            passes.append("static contract satisfied: IBRION=-1 and NSW=0")
        else:
            failures.append(f"static contract failed: IBRION={ibrion}, NSW={nsw}")

    if args.require_lreal_false:
        if is_false(tags.get("LREAL")):
            passes.append("final precision contract satisfied: LREAL=.FALSE.")
        else:
            failures.append(f"LREAL is not false: {tags.get('LREAL')!r}")

    if args.reference_poscar:
        try:
            reference = read_poscar(args.reference_poscar.resolve())
            metrics["reference_to_contcar"] = compare_structures(reference, contcar)
        except Exception as exc:
            failures.append(f"reference-POSCAR audit failed: {exc}")

    pbs: dict[str, object] | None = None
    if args.pbs_record:
        try:
            pbs = parse_pbs_record(args.pbs_record.resolve())
            if pbs.get("exit_status") == 0:
                passes.append("PBS Exit_status=0")
            elif "exit_status" in pbs:
                failures.append(f"PBS Exit_status={pbs['exit_status']}")
            else:
                warnings.append("PBS record did not contain Exit_status")
        except Exception as exc:
            failures.append(f"PBS record parse failed: {exc}")
    else:
        warnings.append("PBS history not supplied; scheduler completion is unverified by this invocation")

    status = classify(failures, metrics, tags)
    result = {
        "status": status,
        "overall_pass": not failures,
        "passes": passes,
        "failures": failures,
        "warnings": warnings,
        "metrics": metrics,
        "incar": {key: tags.get(key) for key in ("SYSTEM", "EDIFF", "EDIFFG", "ALGO", "IBRION", "NSW", "LREAL", "KPAR", "NCORE")},
        "pbs": pbs,
    }

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"STATUS: {status}")
        print(f"OVERALL: {'PASS' if not failures else 'FAIL'}")
        for item in passes:
            print(f"[PASS] {item}")
        for item in failures:
            print(f"[FAIL] {item}")
        for item in warnings:
            print(f"[WARN] {item}")
        print("METRICS:")
        for key, value in metrics.items():
            print(f"  {key}: {value}")

    return 0 if not failures else 1


if __name__ == "__main__":
    sys.exit(main())
