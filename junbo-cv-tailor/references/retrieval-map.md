# Database Retrieval Map

Repository: `stloendays/Database`

## Repository governance

- Read [`DATABASE_ARCHITECTURE.md`](../../../DATABASE_ARCHITECTURE.md) for source-of-truth precedence, metadata schema, relationship rules and update order.
- Evidence facts: `10_经历项目/`; relationships: `10_经历项目/00_索引/项目关系图谱.md`; capability mapping: `20_能力地图/`; CV rules and application state: `50_CV数据库/`.
- `30_输出/` and this retrieval map are derived views/caches. Resolve every factual conflict against the current canonical evidence record.
- After structural edits, run `python tools/repo_audit.py --strict`; GitHub Actions runs the same audit on push and pull request.

## Always consult for final CV work

- `50_CV数据库/README.md`
- `50_CV数据库/PERSONAL_PROFILE.md`
- `50_CV数据库/01_规则/CV_VISUAL_LAYOUT_STANDARD.md`
- `50_CV数据库/01_规则/CV_DESCRIPTION_ALIGNMENT_STANDARD.md`
- `50_CV数据库/01_规则/HR_READABILITY_STANDARD.md`
- `50_CV数据库/01_规则/ROLE_DEPENDENT_PROJECT_POSITIONING_STANDARD.md`
- `50_CV数据库/01_规则/ROLE_SPECIFIC_PROJECT_NARRATIVE_STANDARD.md`
- `20_能力地图/Master Skill Inventory.md`
- `20_能力地图/Master Coursework Inventory.md`
- `20_能力地图/Programming and Query Languages.md`
- `20_能力地图/Competition and Award Inventory.md`
- `10_经历项目/00_索引/项目关系图谱.md`

## LLM post-training / Agentic reinforcement learning

- `10_经历项目/02_项目与科研/ChemSearch - Verifiable Reward Post-Training for Tool-Using Scientific Agents.md` — SFT/QLoRA, DPO, GRPO, reward model/PPO, scientific verifiers and ChemAgent-Bench.

## Harness Engineering / CV and interview corpus

- `50_CV数据库/02_素材库/HARNESS_ENGINEERING_CV_INTERVIEW_CORPUS.md` — bilingual role-specific bullets, pitches, technical explanations, STAR stories, interview Q&A and ATS keywords for Catalyst Modeling Harness.

## Core evidence files

### Education / laboratory

- `10_经历项目/01_课程与教育/National University of Singapore MSc Research Chemistry.md`
- `10_经历项目/01_课程与教育/University of Nottingham Ningbo China Education.md`
- `10_经历项目/01_课程与教育/Surface Science and Thin-Film Characterization Laboratory.md`

### Computational chemistry / catalysis / AI for Science

- `10_经历项目/02_项目与科研/Catalyst Modeling Harness - Scientific Agent Harness Engineering.md`
- `10_经历项目/02_项目与科研/Strong Metal-Support Interaction and Interfacial Reconstruction of Rh-CeO2 under Reactive Environments.md`
- `10_经历项目/02_项目与科研/MPNN Molecular Graph Representation Learning - NUS.md`
- `10_经历项目/02_项目与科研/ML-Enabled High-Throughput Bimetallic Catalyst Screening Project.md`
- `10_经历项目/02_项目与科研/Catalyst Agent and AI Data Operations for Electrochemistry.md`
- `10_经历项目/02_项目与科研/Catalyst Longevity Benchmark.md`
- `10_经历项目/02_项目与科研/Automated Bayesian Optimization Workflow.md`

### Semiconductor / process / materials

- `10_经历项目/05_实习与工作/Process Engineering Intern - Lubrizol.md` — polymer manufacturing, laboratory process development, pilot-scale validation, product/process scale-up, industrial manufacturing introduction, high-performance coatings stability monitoring with Minitab across 40 production batches (100 samples), Cpk 0.75→1.25 (+66.7%), defect rate 9%→4% (55.6% relative reduction), PCG DT analytics, PI Vision, alarm/interlock management and P&ID updates; Process Optimization department, confirmed ABB/Emerson DCS use and PHA support scope (specific review/deliverables pending)
- `10_经历项目/05_实习与工作/Assistant Process Engineer - Shanghai Lianfeng Gas.md` or the current renamed process-internship record — process simulation, balances and reaction-furnace CFD
- `10_经历项目/05_实习与工作/Materials Informatics and Workflow Automation Intern - Ningbo Yinjun Technology.md`
- `10_经历项目/02_项目与科研/Hydrogen Production Plant Design.md` — Aspen Plus, AutoCAD PFD/P&ID, ATR + CCS plant design, utilities and engineering drawings.
- `10_经历项目/02_项目与科研/Hydrogen Purification via Pressure Swing Adsorption - PSA.md`
- `10_经历项目/02_项目与科研/Pd-Gate MOSFET Sensor for Hydrogen Leak Detection.md`
- `10_经历项目/02_项目与科研/Techno-Economic Analysis of 50 tday Hydrogen Plant.md`
- `10_经历项目/02_项目与科研/Life Cycle Assessment of Hydrogen Production ATR CCS.md`
- `10_经历项目/02_项目与科研/Dynamic Modeling and Cascade Control of an Industrial Heat Exchanger.md` — MATLAB/Simulink dynamic modeling and cascade PID control.
- `10_经历项目/01_课程与教育/Process Simulation - Heat Exchanger and Cooling-Water System Coursework.md`
- `10_经历项目/02_项目与科研/Industrial Water Treatment System Design - Engineering Week.md`
- `20_能力地图/Process Electrochemistry Statistics and Semiconductor Fundamentals.md`

### AI / algorithms / agents

- `10_经历项目/02_项目与科研/Catalyst Modeling Harness - Scientific Agent Harness Engineering.md`
- `10_经历项目/02_项目与科研/MPNN Molecular Graph Representation Learning - NUS.md`
- `10_经历项目/02_项目与科研/Superpower - MCP Agent Tool Execution System.md`
- `10_经历项目/02_项目与科研/Catalyst Agent and AI Data Operations for Electrochemistry.md`
- `10_经历项目/02_项目与科研/FlavorSearch Multi-Fruit Flavor Molecule Database.md` — Playwright browser automation, web-data ingestion, MySQL and Node.js/Express REST API.
- `10_经历项目/02_项目与科研/Automated Bayesian Optimization Workflow.md`
- `10_经历项目/02_项目与科研/Multimodal Maturity Detection System Development.md`

### Research / publications / competitions

- `10_经历项目/02_项目与科研/Processed Peach Juice Chemical Pattern Shift.md`
- `10_经历项目/02_项目与科研/Hybrid Kinetics of CaSO4 Carbothermal Reduction.md`
- `10_经历项目/04_比赛与奖项/`
- `20_能力地图/Competition and Award Inventory.md`

## Role-family prioritization

### Semiconductor Process / PI / Yield / Metrology

Prioritize:
1. Surface Science & Thin-Film Characterization
2. Process Engineering Internship
3. Hydrogen capstone submodules that close the JD gap: MOSFET sensing, PSA/process-gas, SPC/DOE, process control
4. NUS surface/interface research
5. Data/ML only when the JD explicitly values manufacturing analytics/AI

### TEM / Materials Characterization

Prioritize:
1. TEM/SEM/AFM/XRD/BET and thin-film work
2. NUS surface/interface research
3. Wet chemistry/electrochemistry hands-on evidence
4. Materials R&D internship
5. AI workflow only as a secondary differentiator

### Chemical / Process / Energy / Hydrogen

Prioritize by role emphasis:
1. **Process Development / Pilot / Manufacturing Scale-up:** Lubrizol Process Engineering Internship — completed pilot-scale validation, product/process scale-up and industrial manufacturing introduction, supported by product-quality analysis.
2. **Process Improvement / Statistical Quality:** Lubrizol — Minitab-based high-performance coatings stability analysis across 40 production batches (100 samples); Cpk 0.75→1.25 (+0.50; +66.7%) and defect rate 9%→4% (−5 percentage points; 55.6% relative reduction), alongside Cpk/Ppk analysis.
3. **Process Digitalization / Process Safety / Manufacturing Optimization:** Lubrizol — PI Vision process monitoring, Power BI-based DT analytics, batch-to-quality data integration, alarm/interlock management, P&ID updates and polymer-process optimization. For PHA / process-safety JDs, retrieve the new PHA module in the internship record; use role scope and evidence status to tailor hazard identification, safeguard review and action tracking.
3. **Industrial Process Engineering / Simulation:** Shanghai Lianfeng Gas Internship — HF production process analysis, Aspen Plus, material/energy balances and ANSYS Fluent reaction-furnace CFD.
4. **Process Design / Plant Engineering:** Hydrogen Production Plant Design; use PSA, TEA and LCA as linked capstone submodules according to JD.
5. **Process Control / Equipment Performance:** Heat-exchanger dynamics and cascade control.
6. **Flowsheet / Thermodynamics / Unit Operations:** Aspen Plus / ANSYS Fluent / HYSYS and process-design evidence.

### AI Search / LLM / Agent

Prioritize:
1. Superpower, including Chrome Web Store release and 100+ GitHub-star community signal when useful
2. MPNN graph representation learning
3. RAG/materials-informatics internship
4. Multimodal model evaluation
5. FlavorSearch search/retrieval system
6. Catalyst Agent when agentic scientific decision-making is relevant

### AI Agent / Scientific Harness Engineering

Prioritize:
1. Catalyst Modeling Harness for scientific-agent runtime, deterministic model execution, physics/engineering verification, evidence provenance and reproducible evaluation
2. ChemSearch for scientific tool-use policy post-training and model evaluation
3. Superpower for cross-surface MCP tool execution and agent runtime integration
4. Monitor Hub for persistent research-job state and control-plane engineering
5. Tony Desktop Client for C++20/Qt 6 desktop application engineering, CMake and Qt WebSockets
6. Tony Edge LLM Gateway for FastAPI/WebSocket runtime integration
7. Tony CI/CD and Linux Service Deployment for Linux/systemd operations and GitHub Actions automation
8. Catalyst Agent for catalyst-to-process/economic decision modeling

### AI for Science / Scientific ML

Prioritize:
1. Rh/CeO2 integrated DFT + gas-cell TEM/EELS + interface reconstruction
2. MPNN on OCP-100k with current 12%-15% prediction improvement and Top-100 DFT-validation hit-rate evidence
3. ML-enabled high-throughput bimetallic catalyst screening
4. Catalyst Agent / Catalyst Longevity / Automated Bayesian Optimization according to JD emphasis
5. Catalyst Modeling Harness when the JD emphasizes scientific-agent infrastructure, deterministic verification and reproducibility
5. Materials Informatics internship or Hybrid Kinetics as complementary evidence

### Water / Environmental / Utilities

Use undergraduate major display variant `Chemical and Environment Engineering` when appropriate. Prioritize:
1. Industrial Water Treatment System Design - Engineering Week
2. Molten-Salt Phosphogypsum to Battery Materials
3. Hydrogen / LCA / resource-conversion projects
4. Process simulation / thermodynamics / separations / utilities / control
5. Biodiesel / waste-treatment evidence as a complementary sustainability signal

### Smart Agriculture / Embedded / Multimodal Sensing

Consult the project relationship graph. Prefer one flagship multimodal sensing project, then add ESP32 as supporting embedded/IoT evidence and NIR/HSI as methodological complement. Do not give two overlapping multimodal projects large space unless they clearly prove different hiring signals.

## Relationship and parent/submodule rules

`Hydrogen Production Plant Design | Final-Year Design` is one project family. Its PSA, Pd-gate MOSFET, TEA and LCA modules can be foregrounded or hidden, but must not be counted as independent unrelated projects when applying the one-page overlap filter.

The Smart Agriculture & Fruit Quality Intelligence cluster contains overlapping/supporting projects; consult `项目关系图谱.md` before combining them. `overlaps_with` entries normally should not both receive full-size bullets on one page, while `supports` and `methodologically_complements` can be paired when they close different JD gaps. Database-structured relationships guide retrieval only and must not be presented externally as historical integration unless confirmed.

## ATOMALIGN / RANKSHIFT (2026-12-13)

- ATOMALIGN: `10_经历项目/02_项目与科研/Decision-Aligned Post-Training of Atomistic Models for Catalyst Screening.md`. Use for scientific ML, atomistic foundation-model adaptation, LoRA, force retention, decision-focused learning, active learning and matched evaluation. Current 12-13 evidence supersedes early 1.1 head-only summaries. Distinguish real backbone training from frozen-physics risk reranking; use role-specific HR bullets and precise pilot/holdout scope.
- RANKSHIFT: `10_经历项目/02_项目与科研/Catalyst Agent and AI Data Operations for Electrochemistry.md`. Use for chemical/process engineering, reaction engineering, TEA, multiscale ranking and inverse design. Oxford collaboration is specific to this canonical project; the portfolio alias does not create a new experience.
- Both names are optional display aliases with descriptive subtitles; preserve the two stable evidence families. See PROJECT_ROLE_VARIANTS.json and current evidence pages.


## Data Science / Analytics / BI / ML / Data Engineering retrieval (mandatory)

Read `20_能力地图/Data Science and Industrial Analytics.md` for the source-linked selection matrix and `20_能力地图/Master Skill Inventory.md` for the full skills. Retrieve current source evidence for Lubrizol, MCM battery SOC, processed peach, FlavorSearch, MPNN, ATOMALIGN, PUR/Ningbo Yinjun, distillation soft sensing and scientific harness as appropriate. Match the JD to skills and classify evidence before calling any skill a learning gap. Data-focused roles should foreground data work and evaluation rather than defaulting to a chemical-only narrative.
