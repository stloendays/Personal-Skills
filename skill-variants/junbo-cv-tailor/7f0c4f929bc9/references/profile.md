# Junbo Tong - CV Evidence Snapshot

Use this only as a compact cache. When GitHub is connected, current canonical records in `stloendays/Database` override this file.

## Education and display rules

- M.Sc. by Research in Chemistry | National University of Singapore | Aug 2026-Jun 2028 | current/active, not incoming.
- B.Eng. | University of Nottingham Ningbo China | Sep 2022-May 2026.
- Undergraduate overall average: **64/100**. Preferred English display: `Overall Average: 64/100`.
- The legacy `GPA: 3.5/4.0` rule is superseded by the current Personal Profile; do not use or infer a 4.0 GPA unless a newer explicit user correction provides one.
- Allowed undergraduate major labels for CV tailoring: `Chemical Engineering` or `Chemical and Environment Engineering`; show one based on the target role.
- Language must be a standalone Education line: `Language: English (IELTS 7.0), Mandarin (Professional)`.

## Programming / query languages

- Python
- R
- MATLAB
- SQL
- C/C++
- JavaScript

Do not display TypeScript, Git, Bash/Shell, or a GitHub repository URL in visible CVs.

## Current NUS Rh/CeO2 interface research

**Strong Metal-Support Interaction and Interfacial Reconstruction of Rh/CeO2 under Reactive Environments | Aug 2026-Present**

- Integrates periodic DFT/VASP with hands-on TEM, gas-cell in-situ TEM, atmosphere/temperature switching, and EELS.
- Current Stage-2 structural search converged **18 CeOx/Rh(111) interface/reference systems** under a consistent spin-polarized PBE+U workflow.
- Lowest-energy Ce2O3-like layer candidate: Rh36Ce4O6 with two interfacial oxygen vacancies; **E_int = -3.28 eV**, about **0.86-1.30 eV** below other searched Ce4O6 layer variants.
- Ce2O3 cluster candidate 10a reconstructed with one O in a Rh three-fold hollow and both Ce atoms contacting Rh; about **0.77 eV** below 10b.
- Same-stoichiometry starting structures can differ by about **0.8-1.3 eV** after relaxation, supporting multi-start geometry optimization as a physical modeling requirement.
- Supported CeO2-like/Ce2O3-like layer crossover: **delta_mu_O = -0.95 eV** versus bulk boundary near **-2.02 eV**, indicating Rh-interface stabilization of the reduced layer at less reducing conditions.
- Experimental evidence includes high-temperature crystalline double-layer SMSI, low-temperature amorphous SMSI, rapid weakening under CH4-rich gas, regeneration under CO2-containing gas, ~0.29 nm Ce2O3-like spacing, and EELS support for reduced-ceria surface coverage.

## MPNN molecular graph representation learning | NUS | Feb 2026-May 2026

- Trained/fine-tuned a Message Passing Neural Network on an Open Catalyst Project OCP-100k subset.
- Current canonical metric: primary energy/force prediction metric improved **~12%-15%** versus baseline.
- Top-100 downstream DFT-validation hit rate improved from **~30% to 45%-50%**.
- The older `23% baseline improvement` and generic `~30% screening improvement` figures are superseded and must not be used.
- Exact Energy-MAE-vs-Force interpretation remains unresolved; use the safe `primary energy/force prediction metric` wording until further confirmed.

## ML-enabled high-throughput bimetallic catalyst screening | UNNC | Jan 2026-Apr 2026

- User-confirmed actual project.
- Independently assembled **1,200-1,500** surface/adsorption-site samples.
- ANN surrogate: **~0.18 eV RMSE**, **~0.12 eV MAE** on the recorded test set.
- Screening efficiency **~5x** versus brute-force DFT; **~80%** estimated compute saving.
- Prioritized **Top 10-20** high-potential candidates.

## Industrial Water Treatment System Design | Engineering Week | Mar 2024

Role: Process & Control Systems Engineer.

- Raw river water: ~85 NTU turbidity, ~320 mg/L TDS.
- Optimized PAC/PAM dosage pair to **15/2 mg/L**, reducing floc settling time by **40%**.
- Designed a **1 m3/h** pilot treatment train with silica-sand/anthracite dual-media filtration.
- Ergun-equation filter-bed pressure drop: **~1.2 bar**; feed pump selected at **2.2 kW**.
- Reverse-osmosis recovery: **75%**.
- Drafted a **20+ node P&ID**; designed cascade PID dosing for pH **7.2-7.5** and automated backwash at **0.8 bar differential pressure**.
- Final turbidity **<0.2 NTU** (>99.7% removal), conductivity **<15 uS/cm**, estimated specific energy consumption **~1.8 kWh/m3**.
- For interviews, describe 15 mg/L PAC + 2 mg/L PAM as a dosage pair; do not imply a universal boiler-water standard unless the specific standard and full chemistry are documented.

## Superpower | AI agent tool-execution platform | Jun 2026-Aug 2026

- Tony-led Oxford x NUS collaborative project; modified derivative of MCP SuperAssistant with upstream MIT attribution preserved.
- Cross-surface architecture spanning a Chrome Manifest V3 extension and Qt 6/C++20 desktop client, with shared MCP routing/policy infrastructure.
- Publicly released the browser extension on the **Google Chrome Web Store**.
- Associated public GitHub repository surpassed **100 stars** as of Sep 2026.
- Use Chrome Web Store release and 100+ stars as public-release/community-interest signals only; do not infer active-user count, revenue, retention, or commercial adoption.
- Do not claim the project was written entirely from scratch or sole-authored; do not display TypeScript in the CV.

## Surface Science & Thin-Film Characterization

- Spin coating: **3,000 rpm, 30 s**.
- Dip-coating withdrawal: **100 mm/min**.
- Annealing: **450 C**.
- Film thickness: **~80 nm**.
- XRD: **10-70 deg 2theta**, estimated crystallite size **18.5 nm**.
- AFM: **5 x 5 um2**, **Rq = 1.2 nm**.
- BET specific surface area: **45.8 m2/g**.
- Hands-on characterization inventory includes TEM, SEM, AFM, XRD, BET, plus current NUS gas-cell TEM/EELS evidence.

## Materials Informatics & Workflow Automation Internship | Ningbo Yinjun Technology | Jun 2026-Aug 2026

- Always state the real polyurethane reactive hot-melt adhesive R&D context when used.
- **3,000+** records, **200+** formulations/candidates, **800+** LAMMPS jobs.
- Workflow cycle reduced from **48 h to ~12 h**.
- Bayesian optimization / active learning avoided roughly **60%-65%** of the search space in the current canonical inventory.
- MySQL, RAG/materials knowledge workflow, Python/LAMMPS automation, Dify, Ollama, Docker.

## Process Engineering Internship | Shanghai Lianfeng Gas | Jun 2024-Sep 2024

- Acid-production process analysis using Aspen Plus, ANSYS Fluent, and material/energy balances.
- Evaluated temperature, pressure, flowrate, and energy-use trends.
- Estimated **7% energy-use reduction** from the proposed optimization direction.

## Dynamic Modeling & Cascade Control of an Industrial Heat Exchanger

- Integral absolute error reduction: **44.6%**.
- Maximum disturbance deviation: **6.4 C -> 2.2 C**.
- Settling time: **310 s -> 145 s**.

## Hydrogen Production Plant Design | Final-Year Design | Aug 2025-May 2026

Treat as one integrated capstone; Junbo led a 5-member team.

- **50 t/day** autothermal-reforming + carbon-capture hydrogen plant.
- Aspen Plus process simulation and material/energy balances; **18 MW** utility estimate/grid integration.
- Carbon-capture target: **>=95 mol% CO2 at >=10 barg**.
- AutoCAD process-flow diagram, piping and instrumentation diagram, plant layout, plan/elevation/side views, and piping isometrics.

### Pressure swing adsorption submodule

- Zeolite 5A + activated-carbon dual bed; **5-8 bar**.
- **>99.9% H2 purity**, **>85% H2 recovery**.

### Pd-gate MOSFET H2 sensor submodule

- **50-1000 ppm H2**, response time **<10 s**.

### Techno-economic analysis - user-confirmed final values

- CAPEX **USD 15 million**; OPEX **USD 2.5 million/year**.
- IRR **22%**; NPV **USD 8 million**; payback **4.5 years**.
- Heat-integration energy-cost reduction **12%**.

### Life-cycle assessment - user-confirmed final values

- Cradle-to-gate carbon intensity **4.5 kg CO2-eq/kg H2**.
- Carbon-footprint reduction versus conventional steam-methane reforming: **30%**.
- LCA software remains unconfirmed; do not claim SimaPro or openLCA.

## Research Assistant | UNNC

- Heterogeneous experimental/sensor-data pipelines and model validation.
- Multimodal fruit-quality work with **>90% classification accuracy**.
- Peach-juice processing across eight fresh/thermal/high-hydrostatic-pressure conditions; identified a **400 MPa / 5 min** process/chemical transition.
- Always state the real object: peach juice.

## AOR electrocatalyst stability / electrochemistry

- User-confirmed hands-on cyclic voltammetry, electrochemical impedance spectroscopy, chronoamperometry, and Tafel-analysis experience.
- **1,000+** accelerated degradation cycles and **~85%** retained initial current density in the recorded stability project.
- Do not overstate a deactivation mechanism beyond current evidence.

## Competitions / awards naming cache

Always include the competition plus Junbo's own project/topic/title.

- Mathematical Contest in Modeling - Smartphone Battery SOC & Time-to-Empty Modeling | Honorable Mention (Top 20%), 2026.
- Young Persons' Lecture Competition - `Fruit Wearables: Catalyst-Programmed Ethylene Detection Sensor` | Second Place, 2025.
- AstraZeneca Project iDEA 2026 - `AlveoliGuard TikTok Game` | Team Submission, 2026; do not call it an award.
- China International College Students' Innovation Competition, Shanghai Division - `Recyclable Furniture Design and Invention` | Silver Award, 2024.
- MVAA 2026 status must be checked in the current database before presenting as completed/awarded.
