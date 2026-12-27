# Research design and release checks

## Work through a project in versions

A version should answer a question the prior release could not answer. Identify the base release and all earlier grid states; freeze a proposed set of physical-group keys. A geometry key can be formed from molecular identity + canonical geometry specification + physical settings, not from filename alone. A physical group can be an entire pressure/composition curve, molecule family, polymer topology, or a full process scenario.

Maintain a small release index:

| Field | Meaning |
| --- | --- |
| Dataset ID / short display name | Stable data identity plus a memorable brand name |
| Version / canonical DOI | Exact published data version and persistent citation |
| Independent physical groups | Unique accepted testable systems/conditions |
| Native solver evaluations | Accepted actual evaluations, separate from controls |
| Derived/related observations | Coordinates, fields, time steps, descriptors; not independent samples |
| Quality gate | Predefined acceptance criteria, solver and reference version |
| Group split | Train/validation/test or in/out-of-domain group lists; stable seeds |
| Data and code licensing | Separate, explicitly selected authorization |
| Mirror URL and commit/version | Only confirmed current external releases |
| Manifest | SHA-256 of files and source/verification provenance |

## Data-cleaning release procedure

- Start from a verified original archive into a new working copy. Inspect dictionaries and the actual primary keys/status columns; do not guess a universal column named `status` is a failure flag.
- Explicitly identify integrity failures (e.g. SCF not converged, solver nonzero exit, residual/energy force threshold failure, nonfinite value, failed independent comparison), and accepted reference cases. Build an accepted parent-key set at each table level.
- Filter dependent tables to accepted parents and remove failure-only/attempt diagnostics. Keep a valid classification label such as a converged optimal infeasibility certificate or an unreachable inverse target; for a numeric target that has no meaningful value, use a clearly separate classification table rather than manufacturing a regression label.
- Validate referential closure, keys, counts, finite numeric columns where required, schema and file hashes. Check each CSV/Parquet and any field array, coordinate file or Notebook input against the relevant accepted IDs. Keep privately archived provenance and avoid falsifying attempted vs accepted counts.
- For a published data change, create a new version from the accepted source; do not overwrite historical bytes under the same DOI. Public previews and mirror archives must use the same exact published version. If the platform preserves earlier versions, point users to the current clean release and retain valid citations.

## Example challenge panels

| Domain | Ordinary coverage | Hard panel | Validation and decision metrics |
| --- | --- | --- | --- |
| Quantum molecular physics | More independently defined molecules and geometries | Whole-family/element holdout; fixed low/high fidelity budget | Same-geometry high-level reference; MAE and rank regret |
| Conformer screening | New molecular identities and starting conformers | Unseen scaffold/family, ranking-sensitive near degeneracy | Coordinate/energy re-evaluation and regret under reference labels |
| Reaction equilibrium | More pressure, temperature and composition groups | Complete curve holdout; near-peak feasibility boundaries | Independent equilibrium solver; false feasible, missed feasible, conditional temperature MAE |
| CFD and transport | More physical configurations, fluids and regimes | Nonlinear rheology, near-transition/mesh stress, coupled parameter migration | Independent solution and grid convergence; profile/flux and decision errors |
| Polymer thermodynamics | New parameter and composition groups | Near-critical phase boundaries and very small phase fractions | Independent global/local stability checks; classification and composition error |
| Semiconductor numerical transport | New independent physical groups | Combined domain shift and inverse identifiability under noise | High-accuracy independent solve; held-out prediction and uncertainty |
| Process/energy optimisation | New full operating scenarios | Disturbances, tightly constrained and inverse feasibility | Independent optimization audits, feasibility, cost or regret |

A simulation is not a measurement. A true solver failure is never evidence that a physical target is impossible. Use abstract physical parameters if no authorized experimental data are present.

## Dataset card and notebook

Card example:

> **MatterAtlasFlow** — non-Newtonian flow and transport benchmark. The dataset contains [accepted cases] computed using [solver/version]. Use the resolved velocity profiles and mesh convergence results for fluid-model evaluation, surrogate prediction and inverse design. Download: [canonical DOI]; license [verified license].
>
> Related Datasets: [verified official URL]; [verified primary data archive].

For the Notebook, give the actual downloadable/input path, validate the data and group keys, plot a meaningful physical relationship, then implement a lightweight, correctly evaluated baseline. Show reported metric, units and group counts from executed outputs. Include a final citation and links. Do not depend on private artifacts or an unapproved new platform.

## Interoperability and clean-room reproduction

For structured scientific datasets intended for research discovery or ML tooling, consider [MLCommons Croissant 1.0](https://docs.mlcommons.org/croissant/docs/croissant-spec.html). Build metadata against the exact accepted archive, not a similarly named or newer private copy. Record stable file IDs, SHA-256 and byte size, typed fields, table row counts, verified simple or composite primary keys, appropriate reference fields and the actual source DOI/version. Keep numeric measurements separate from identifiers and preserve significant leading zeros and categorical labels. A private cleaned candidate is not a new published DOI.

Validate with the official `mlcroissant` reader: stream every record set and compare its full counts to independently parsed files; check all scientific table hashes and key uniqueness. For composite joins that cannot be safely represented by the reader, publish a separate machine-readable relation contract with the exact child/parent fields and verify zero orphan rows. Recover the whole-physical-group split from the actual data and compare assignments across related tables. Run a small, independently reconstructed baseline using only the exact public data and the portable metadata, then compare numerical results against a separate CSV/Parquet implementation and the source reference. Report the verified scope (e.g. local reproduction of known public archive versus actual unauthenticated download). Parser success alone is not scientific reproducibility. Keep every public metadata release tied to its exact data version and publish only with the applicable authorization.

## Final release audit

- Distinct physical group IDs and accepted result count match the manifest.
- No solver/quality failure data, logs or child records under rejected keys in public package.
- Valid negative scientific results stay and are labeled correctly.
- Versioned DOI, Kaggle/Hugging Face card, file hashes, and preview refer to the same released bytes or verified byte-identical table.
- Metadata/license/citation match the actual artifact and visible publication status.
- Code kept private unless the user separately approved the code license and distribution.
