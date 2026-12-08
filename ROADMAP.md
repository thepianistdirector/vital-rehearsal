# Vital Rehearsal outcome roadmap

Generated from [plan/tasks.json](plan/tasks.json); [TASKS.md](TASKS.md) contains the complete contracts. [STATUS.md](STATUS.md) separates implementation, automated results, scientific evidence, human review and public release.

Become the open, tamper-evident verification harness and flight recorder for computational physiology and synthetic care-process modeling: turn weeks of fragile notebook archaeology, hidden calculus defects, and silent parameter extrapolations into a 5-minute offline reproducible evidence bundle across CellML/Pulse physiological models, STRESS-DES care-process queues, versioned model applicability cards, and audited one-way coupling — with zero real patient data and zero clinical claims.

**217 successor outcomes; 220 native-publication outcomes; 28 waves.** The original 27 records and nine original waves remain unchanged in [lineage](plan/lineage/foundation-2026-09-07/plan__tasks.json). Their 24 aggregate research outcomes are mapped to successors and not counted twice in the native plan.

## Roadmap at a glance

Vital Rehearsal lets researchers rerun a published computer model of the heart and lungs, or a simulated care queue, and lets anyone else check whether the same inputs reproduce the reported outputs. Every run is sealed, every failure is kept, and everything needed to check it fits in one offline folder; the goal is that a stranger can rerun it on their own laptop in about five minutes.

### Next 3 months

#### December 2026

First, make the tool easy to pick up and make each model's limits impossible to miss. A newcomer gets a setup check, a quickstart that CI runs on every change, stable error codes and a glossary. Then every report shows what its model covers and leaves out, retired model card versions point old studies to a replay route, and contradicting evidence stays visible.

- **Dec 8-21: Anyone can install and check it** — A newcomer installs Vital Rehearsal from a clean checkout, checks their setup with one command, follows a quickstart that CI keeps honest, and gets a stable, documented code for each way a study or bundle can be rejected today.
- **Dec 22-Jan 4: Model cards guard every run** — Every study is checked against its model's card before it runs, and each report shows what the model covers, what it leaves out, which card revisions are retired and any evidence against it.

#### January 2027

Next, make numbers and model files trustworthy at every boundary. Every value that moves between parts of the tool carries its unit, reference point and kind, and a mismatch is refused before anything runs. Every model file gets a paper trail: where it came from, who may reuse it, how it was transformed and whether the original was later corrected.

- **Jan 5-18: Units are checked at every boundary** — Every number that crosses between parts of the tool carries its unit, reference point and kind, and a wrong one is stopped before anything runs.
- **Jan 19-Feb 1: Every model file has a paper trail** — For each model file you can see where it came from, who may reuse it, how it was transformed and whether the original was later corrected, and nothing runs without those records.

#### February 2027

Finally, make failure loud and the care-queue model honest. A changed output, a broken worker reply or a solver failure ends as a named failure with its raw diagnostics, and two bundles can be compared number by number. The synthetic care queue gains tie rules, capacity proofs, abandonment, seeded replications and an independent checker, all matched against hand-worked answers. In early March a 1.0 release candidate that meets the v1.0 proof bar (clean CI reproduction, versioned model cards, strict unit contracts) goes to the maintainer for a release decision.

- **Feb 2-15: Failures and drift cannot hide** — A changed output, a broken worker reply or a solver failure ends as a named failure with its raw diagnostics kept, and two bundles can be compared number by number.
- **Feb 16-Mar 1: Care queues match hand-worked answers** — The synthetic care-queue model handles ties, shared capacity, abandonment and seeded replications, and every behaviour is checked against answers worked out by hand.

### 12 months

**Q1 (Dec 2026 - Feb 2027): a trustworthy foundation.** At the end of the quarter someone can install the tool in minutes, check their setup, rerun the Ben-Tal heart-lung model and a synthetic care queue, see each model's limits inside every report, have wrong units refused before a run, and trace where every model file came from. Today they can rerun the model, but the limits, unit checks and paper trail are not enforced.

**Q2 (Mar - May 2027): more models, honest sensitivity.** At the end of the quarter someone can audit three rights-cleared heart, lung or circulation models side by side under the same rules, see which conclusions flip under small parameter changes, and tune a model without ever touching the data kept back to confirm it. Today only one physiology model is admitted and none of this is automatic.

**Q3 (Jun - Aug 2027): care timing meets physiology, under review.** At the end of the quarter, once a qualified domain reviewer has approved the mapping, someone can rehearse how a synthetic delay in care shifts a model's physiology across a whole synthetic cohort, with every failed or impossible cohort member still counted. Today the queue and the physiology run separately and cannot be linked.

**Q4 (Sep - Nov 2027): an open-review standard.** At the end of the quarter someone can hand a reviewer one archive that reproduces every model, cohort and linked run offline in minutes, export it to the COMBINE/OMEX and SED-ML community formats, and show reproduction receipts from an outside lab. Today there is a prerelease and no outside reproduction yet.

### 3 years

By the end of 2029, Vital Rehearsal is how physiology modelling work ships its evidence. Model repositories and journals accept a Vital Rehearsal bundle as the reproducibility artefact; dozens of admitted models carry versioned cards and machine-checked units and conservation rules; a public registry lists reproduction receipts from independent labs; and courses use it to teach credible modelling. For users, checking a model claim drops from weeks of notebook archaeology to minutes, and silent equation errors are caught before publication rather than years after.

### 5 years

By the end of 2031, Vital Rehearsal is a community-run open standard and harness for credible computational physiology and synthetic care-process rehearsal. Libraries of linked subsystem models (heart, lungs, circulation, kidney, metabolism) come with qualified-review records, and the credibility evidence that model assessment frameworks ask for is produced automatically as a by-product of every run. Teams rehearse care-process changes against physiology on synthetic populations before designing any real-world study, still with no patient data in the tool. For users, trust in a computational physiology result becomes something anyone can verify, not something they take on faith.

## 12-Month Vision & Purpose

Computational physiology and healthcare operations modeling face a serious reproducibility and trust gap: public model encodings can carry undetected equation inconsistencies (as Vital Rehearsal measured numerically in its first admitted Ben-Tal 2006 CellML combination exposure — a source encoding discrepancy, not an empirical claim about the original paper), implicit unit assumptions, cherry-picked calibration fits, dropped solver failures, and unverified extrapolations, while care-process models remain disconnected from physiological dynamics or coupled through opaque scripts. Vital Rehearsal aims to change this for computational biology researchers, biomedical engineers, scientific Python developers, and skeptical reviewers by making every physiological and synthetic care-timing claim inspectable, contract-enforced, failure-retaining, and independently reproducible offline from a single checksummed bundle.

Within 12 months, any researcher or journal reviewer can drop a rights-cleared CellML (or bounded Pulse subsystem) model and synthetic care-process specification into Vital Rehearsal, enforce versioned model applicability cards and dimensional/reference-frame unit contracts, detect upstream equation or conservation defects, run leakage-proof calibration-vs-confirmation and sensitivity campaigns, execute qualified-review-gated one-way coupled rehearsals over correlated synthetic cohorts, and publish a portable offline evidence bundle (source archive, raw trajectories, negative/failed attempts, and accessible HTML report) that an independent lab can reproduce bit-for-bit in under 5 minutes without private credentials.

### What Must Be True to Hit This Target

- Automated verification backbone lands first: clean Linux CPython 3.12 CI reproduction, immutable versioned model applicability cards with PARTIAL extrapolation gating and unsupported-transition rejection (Wave 106), and dependency-free semantic unit, reference-frame, quantity-kind, and conservation-residual contracts (Wave 108).
- Multi-model physiology breadth is proven beyond one benchmark: safe archive/non-patient intake quarantine (Wave 107) admits at least two additional rights-cleared CellML or bounded Pulse subsystem models alongside Ben-Tal 2006 (pending owner clarification on Pulse subsystem scope in BLOCKERS.md).
- Leakage-proof methodological rigor becomes automatic: reproducible local/global sensitivity sweeps (Wave 113) and strict separation of calibration search from frozen confirmation splits (Wave 114) reject seeded leakage and keep failed attempts in reported denominators.
- Care-process and coupled rehearsals clear scientific governance: standalone STRESS-DES queueing with transport delays and warm-up windows (Wave 109) precedes any coupling; at least one qualified domain reviewer approves a bounded one-way event mapping before barrier-checked coupled rehearsals (Wave 110) and correlated synthetic cohorts (Waves 111–112) ship.
- External open-review adoption becomes real: independent external researchers reproduce public releases on separate machines, COMBINE/OMEX/SED-ML verified-subset export unlocks interoperability with Physiome tooling, and strict non-clinical/no-patient boundaries remain enforced in code and CI.

## 12-Month Quarterly Arc (Q1–Q4)

### Q1: Trustworthy v1.0 Foundation — Verifiable Contracts, Model Cards & Semantic Units (Waves 101–108)

**What ships:** Green Linux x86_64 CPython 3.12 CI end-to-end reproduction; immutable versioned model applicability cards (represented vs omitted mechanisms, separated evidence categories, PARTIAL extrapolation gating, unsupported-transition rejection); dependency-free semantic unit, reference-frame, and quantity-kind contract module; safe archive intake quarantine and patient-derived metadata rejection.

**What a user can do:** A researcher or scientific Python contributor installs Vital Rehearsal in a clean venv, seals and reproduces the Ben-Tal 2006 CellML exposure and synthetic FCFS schedules, inspects versioned applicability cards with explicit mechanism exclusions and separated evidence badges, catches wrong-frame/wrong-kind unit bugs before solver startup, and verifies offline HTML/CSV/JSON bundles against tamper-evident manifests.

**Observable outcomes:**
- Every PR executes automated plan validation, quest validation, unit tests, and packaged CLI end-to-end reproduction in CI.
- Changing a model card's supported domain bumps card_revision and invalidates prior study seals; unsupported transitions fail before solver state mutation; declared extrapolations emit PARTIAL and block confirmatory promotion.
- Dimensional round-trip conversions pass known-answer tests while absolute-vs-gauge pressure and same-unit wrong-kind pairs (e.g. flow vs volume) fail pre-execution negotiation.
- Adversarial intake archives (traversal, symlinks, zip bombs) and patient-derived metadata are rejected in automated tests.

### Q2: Multi-Model Physiology, STRESS-DES Queues & Leakage-Proof Sensitivity/Calibration (Waves 109, 113–114)

**What ships:** At least two additional rights-cleared CellML (or owner-approved bounded Pulse subsystem) benchmarks with independent source-based evaluators and conservation-residual checks; full standalone STRESS-DES care-process scheduler (transport delays, warm-up/observation windows, abandonment policies, multi-replication seed accounting); reproducible sensitivity sweep runner and strict calibration-vs-confirmation split isolation.

**What a user can do:** A computational biologist audits multiple physiological models side by side under identical sealing and evidence contracts, distinguishes parameter sensitivity from cross-solver width, runs calibration without touching frozen confirmation data (with seeded leakage automatically caught), and benchmarks standalone synthetic hospital/care queues with known-answer STRESS-DES reports.

**Observable outcomes:**
- Three or more rights-cleared public models execute through the same immutable study, versioned model card, and offline bundle pipeline with documented rights and limitations.
- Standalone synthetic-fcfs reproduces analytical multi-server wait/turnaround/utilization/transport benchmarks with explicit warm-up windows and zero physiology coupling.
- Sensitivity reports separate parameter influence, estimability, and solver width; calibration-vs-confirmation proofs detect injected split leakage and retain every rejected candidate in denominators.

### Q3: Audited One-Way Coupling & Correlated Synthetic Cohorts (Waves 110–112)

**What ships:** Qualified-review-gated one-way coupling event schema and capability negotiation between synthetic care timing and admitted physiology models; barrier-checked exchange audit logs and matched uncoupled-vs-coupled trace diffs; deterministic seeded correlated synthetic cohort generator with infeasibility accounting and paired scenario comparison bundles.

**What a user can do:** Once a qualified domain reviewer approves a bounded event mapping, a researcher rehearses exactly how synthetic care-timing delays shift physiological trajectories across a correlated synthetic cohort, compares matched paired scenarios with every infeasible member and solver failure preserved in the denominator, and audits every barrier crossing.

**Observable outcomes:**
- Uncoupled vs one-way coupled runs share identical seeds/inputs and expose exact barrier-time deltas without claiming treatment efficacy; feedback coupling remains explicitly gated.
- Correlated synthetic cohort generation replays deterministically from explicit seeds, rejects out-of-domain parameter combinations without silent clipping, and separates Monte Carlo sampling variance from model parameter uncertainty.
- Paired scenario bundles retain 100% of failed, timed-out, and infeasible attempts alongside completed comparisons.

### Q4: Open-Review Standard — External Multi-Lab Reproduction, Standards Interop & Subsystem Breadth (Waves 115–127)

**What ships:** Verified-subset COMBINE/OMEX and SED-ML export/round-trip adapter; independent disease-response and aggregate-subsystem model admissions (preserving strict no-patient, no-sequence, no-clinical-advice boundaries); reproducible external-lab verification kit and reviewer-signed applicability dossiers for journal/preprint open peer review.

**What a user can do:** An independent lab or journal reviewer downloads a single checksummed Vital Rehearsal archive (or verified COMBINE/OMEX export), reproduces multi-model, cohort, and coupled benchmarks offline in minutes on a fresh machine, audits contradictory evidence links on model cards, and publishes machine-checkable reproduction receipts.

**Observable outcomes:**
- Independent external researchers reproduce public releases on fresh machines and record verified reproduction receipts.
- Verified-subset SED-ML/OMEX export round-trips supported studies without admitting unreviewed standard features.
- Contradictory results link permanently to affected model cards and historical studies remain reproducible without rewriting prior cards.

The preserved original path is admission and rights → immutable study → real admitted adapter → independent source-based evaluation → durable bundles and recovery → qualified review → authorized public release → external public-artifact reproduction → native plan readback. The current finite v1.0 contract is docs/v1/CONTRACT.md; bounded exact-exposure numerical admission now supplements the original software control. Wave entry dependencies are integration prerequisites; each task’s explicit prerequisites govern work that may proceed independently.

Wave order expresses integration and release horizon, not dates or promised throughput. Later and exploratory scope does not expand the finite current v1.0 contract. Public access: Public 1.0.0rc4 prerelease available at https://github.com/thepianistdirector/vital-rehearsal/releases/tag/v1.0.0rc4. Anonymous checksums and same-host first run verified. See docs/v1/FIRST_RUN.md and docs/publication/v1/receipt.json. Final v1.0, qualified review, external human reproduction and native Tanduna publication remain pending.

## Limits

- Numerical research and synthetic process engineering only; not diagnosis, treatment, clinical validity or benefit.
- Zero real patient data, clinical care guidance, dosing, whole-body engines, or biological engineering.
- Ben-Tal combination exposure admission is bounded numerical reproduction; its derivative inconsistency remains visible.
- Care scheduling remains independent; no physiology-queue coupling is admitted without qualified domain review.
- Human-qualified interpretation, external human reproduction, public release approval and Tanduna publication are separate pending gates.

## Wave 0: Accepted architecture and planning foundation

Outcome: Preserved accepted documentation and repository-plan tooling; no scientific completion inferred.

Release horizon: foundation.

Entry dependencies: accepted historical foundation.

Exit evidence: every assigned acceptance below must be supported at its specified evidence level; unfulfilled human or scientific gates remain pending.

- **VR-F01: Establish the architecture contract.** Define domain boundaries, model applicability, time/unit/conservation and coupling contracts, provenance and lawful-input controls, producer/evaluator separation, result/failure semantics, reproducibility, local recovery, security boundaries and measured scale triggers without claiming scientific implementation. Status: **DONE**.
- **VR-F02: Establish the outcome and dependency roadmap.** Add Wave 0 and four-level programme logic while preserving all original 24 task IDs, acceptance criteria, wave numbers and dependency edges; identify critical constraints, evidence gates, cut order and replanning triggers. Status: **DONE**.
- **VR-F03: Establish the executable next-work packet and repository-plan validation.** Define a bounded VR-001 packet with explicit public benchmark selection questions and justified acceptance, and provide a dependency/DAG/status/navigation validator that supports maintainer promotion of foundation tasks from READY_FOR_REVIEW to DONE. Status: **DONE**.

## Wave 101: One cardiopulmonary case is admissible

Outcome: A maintainer-reviewed decision passes executable completeness, rights, context and comparator gates or preserves HOLD; no model is substituted silently.

Release horizon: 0.1.

Entry dependencies: VR-F03.

Exit evidence: every assigned acceptance below must be supported at its specified evidence level; unfulfilled human or scientific gates remain pending.

- **VR-W01-01: Compare exact candidate completeness.** Compare a pinned Pulse validation case and a published CellML/SED-ML case against all fourteen NEXT_WORK questions; required unknowns produce HOLD. Status: **IMPLEMENTED**.
- **VR-W01-02: Resolve component redistribution rights.** Record separate code, model, scenario, reference and derived-output terms; missing rights prevent acquisition or redistribution of that component. Status: **IN PROGRESS**.
- **VR-W01-03: Map the supported reference context.** A reviewed card states reference subject, mechanisms, observables, horizon and exclusions; unsupported patient or perturbation claims fail admission. Status: **IN PROGRESS**.
- **VR-W01-04: Freeze observable comparison criteria.** Every requested observable has source-linked units, precision and justified criteria fixed before outputs are inspected; guessed thresholds are rejected. Status: **IN PROGRESS**.
- **VR-W01-05: Review the exact numerical dependency graph.** Exact direct and transitive versions, licenses, execution/network behavior, resource needs and replacement path are reviewed before installation. Status: **IN PROGRESS**.
- **VR-W01-06: Establish lawful reference retrieval.** A bounded retrieval recipe identifies immutable executable inputs and numeric references with permitted storage; absent files remain unknown. Status: **IN PROGRESS**.
- **VR-W01-07: Scope qualified context review.** Record reviewer qualifications, exact card revision, interpretation scope and unresolved concerns; unavailable reviewers remain pending. Status: **BLOCKED**.
- **VR-W01-08: Record the benchmark admission decision.** A maintainer-reviewed decision passes executable completeness, rights, context and comparator gates or preserves HOLD; no model is substituted silently. Status: **IN PROGRESS**.

## Wave 102: A study is explicit and executable

Outcome: A documented standard-library control validates supported contracts and catches malformed units without claiming an admitted physiological run.

Release horizon: 0.1.

Entry dependencies: VR-F03.

Exit evidence: every assigned acceptance below must be supported at its specified evidence level; unfulfilled human or scientific gates remain pending.

- **VR-W02-01: Validate immutable study structure.** Unknown fields, missing required values, duplicate JSON keys and unsupported schema versions fail before execution; changes create a new study identity. Status: **RUNTIME VERIFIED**.
- **VR-W02-02: Validate semantic units and supported ranges.** Incompatible units, semantic quantity mismatches, nonfinite numbers and out-of-range inputs fail with named field errors using a documented supported subset. Status: **RUNTIME VERIFIED**.
- **VR-W02-03: Bind source and model identities.** The study identifies exact model/card/source revisions and prevents an admitted fixture from being silently exchanged for another version. Status: **RUNTIME VERIFIED**.
- **VR-W02-04: Bind independent evaluator criteria.** Study identity includes immutable comparator and evaluation settings; a changed tolerance or reference requires a new identity and cannot alter an existing attempt. Status: **RUNTIME VERIFIED**.
- **VR-W02-05: Assign durable attempt identities.** Repeated requests receive distinct attempt identities or explicit reconciliation; no completed attempt can be overwritten by a retry. Status: **RUNTIME VERIFIED**.
- **VR-W02-06: Enforce the declared execution trust boundary.** Patient, controlled-access, unsupported clinical and untrusted-code requests are rejected; reviewed built-in controls remain explicitly non-physiology. Status: **RUNTIME VERIFIED**.
- **VR-W02-07: Expose actionable CLI validation errors.** A researcher can validate a study without running it; invalid input produces a nonzero exit and a field-specific correction without private-path disclosure. Status: **RUNTIME VERIFIED**.
- **VR-W02-08: Exercise the independent contract control.** A documented standard-library control validates supported contracts and catches malformed units without claiming an admitted physiological run. Status: **RUNTIME VERIFIED**.

## Wave 103: The physiology reference actually runs

Outcome: The actual admitted adapter executes the pinned reference inputs and all predeclared observable comparisons are reported with limitations.

Release horizon: 0.1.

Entry dependencies: VR-W01-08, VR-W02-08.

Exit evidence: every assigned acceptance below must be supported at its specified evidence level; unfulfilled human or scientific gates remain pending.

- **VR-W03-01: Translate the admitted fixed input.** The reviewed adapter maps every source-defined initial and boundary value without undocumented defaults; a missing parameter prevents startup. Status: **IN PROGRESS**.
- **VR-W03-02: Capture exact solver environment.** A real adapter run records engine release, solver configuration, runtime and supported CPU environment sufficient to explain numerical differences. Status: **RUNTIME VERIFIED**.
- **VR-W03-03: Respect stabilization and reporting time.** Source-defined stabilization and sample schedule are applied explicitly; pre-stabilization data cannot enter the comparison interval. Status: **IN PROGRESS**.
- **VR-W03-04: Emit source-defined raw observables.** The adapter emits all admitted observable trajectories in declared units and retains original numeric output without hidden smoothing or imputation. Status: **RUNTIME VERIFIED**.
- **VR-W03-05: Bound trusted adapter execution.** Timeout, bounded output and scrubbed subprocess environment are exercised; documentation states these controls are not a sandbox. Status: **IN PROGRESS**.
- **VR-W03-06: Retain numerical and engine diagnostics.** Initialization failure, solver rejection and abnormal process exit preserve raw diagnostics and distinct failure reasons. Status: **IN PROGRESS**.
- **VR-W03-07: Detect adapter protocol drift.** Malformed output, wrong engine identity and missing diagnostics terminate the attempt rather than being interpreted as valid trajectories. Status: **IN PROGRESS**.
- **VR-W03-08: Reproduce the admitted physiology trajectory.** The actual admitted adapter executes the pinned reference inputs and all predeclared observable comparisons are reported with limitations. Status: **IN PROGRESS**.

## Wave 104: Numerical failures cannot masquerade as findings

Outcome: The admitted adapter's real raw trajectory passes completeness and predeclared source-based evaluation, with negative controls and unassessed uncertainties visible.

Release horizon: 0.1.

Entry dependencies: VR-W02-08.

Exit evidence: every assigned acceptance below must be supported at its specified evidence level; unfulfilled human or scientific gates remain pending.

- **VR-W04-01: Parse independent trajectory evidence.** The evaluator checks exact observable set, ordered time grid, row completeness and declared units before calculating any agreement result. Status: **RUNTIME VERIFIED**.
- **VR-W04-02: Report per-observable comparisons.** Each observable reports the predeclared numerical criterion, measured error and bounded conclusion; a scalar score cannot conceal a failed observable. Status: **RUNTIME VERIFIED**.
- **VR-W04-03: Reject invalid and incomplete numerical evidence.** NaN, infinity, impossible supported states and truncated output receive explicit invalid states and no favorable score. Status: **RUNTIME VERIFIED**.
- **VR-W04-04: Verify a hand-checkable contract control.** An independently calculable numeric fixture and a deliberately wrong counterpart exercise comparison behavior; both are labeled non-physiology controls. Status: **RUNTIME VERIFIED**.
- **VR-W04-05: Detect perturbed outputs and applicable balance failures.** A changed output fails its frozen criterion; applicable conservation rules reject an injected residual, while inapplicable conservation is labeled unassessed. Status: **IN PROGRESS**.
- **VR-W04-06: Keep nonconvergence distinct from disagreement.** Nonconverged execution, unsupported input, evaluator error and completed disagreement remain distinguishable in result and CLI exit behavior. Status: **RUNTIME VERIFIED**.
- **VR-W04-07: Retain evaluator and reference provenance.** Every evaluation binds code/settings/reference identity and preserves failures; producers cannot replace criteria inside a retained attempt. Status: **RUNTIME VERIFIED**.
- **VR-W04-08: Evaluate real physiology independently.** The admitted adapter's real raw trajectory passes completeness and predeclared source-based evaluation, with negative controls and unassessed uncertainties visible. Status: **IN PROGRESS**.

## Wave 105: An external researcher can reproduce the case

Outcome: Authorized native tasks and waves expose actual counts, dependencies, scope and 0.1 access; unpublished drafts or pending proposals cannot pass.

Release horizon: 0.1.

Entry dependencies: VR-W04-08.

Exit evidence: every assigned acceptance below must be supported at its specified evidence level; unfulfilled human or scientific gates remain pending.

- **VR-W05-01: Publish atomic local evidence bundles.** JSON metadata, raw outputs, diagnostics and manifest become visible together; incomplete staging never appears as a completed result. Status: **RUNTIME VERIFIED**.
- **VR-W05-04: Package an installable local runner.** A versioned source or installable CLI package declares exact runtime/dependency requirements and lawful fixture or retrieval instructions. Status: **RUNTIME VERIFIED**.
- **VR-W05-02: Recover interrupted attempts without overwrite.** Interrupt after partial output, preserve the prior complete bundle, identify the interrupted attempt and rerun under a reconciled or fresh identity. Status: **RUNTIME VERIFIED**.
- **VR-W05-03: Export limitation-first JSON CSV and HTML.** Offline reports expose scope, provenance, per-observable findings and failures; HTML has labels, keyboard access and usable narrow/zoomed layouts. Status: **RUNTIME VERIFIED**.
- **VR-W05-05: Verify the actual release candidate.** The packaged candidate performs validate-run-evaluate-inspect and interruption recovery on the declared CPU environment with real physiology evidence. Status: **RUNTIME VERIFIED**.
- **VR-W05-06: Obtain qualified wording and user review.** A qualified reviewer assesses the exact claims and a real researcher completes the workflow; agent checks are recorded separately and never substitute. Status: **BLOCKED**.
- **VR-W05-08: Publish the authorized versioned release.** After exact candidate approval and distribution-rights clearance, the public version and artifacts are read back without developer credentials. Status: **IN PROGRESS**.
- **VR-W05-07: Verify public artifact reproduction.** A fresh external researcher obtains the public release and reproduces supported results plus a recovery path; identity, environment and discrepancies are retained. Status: **BLOCKED**.
- **VR-W05-09: Publish and read back the native Tanduna plan.** Authorized native tasks and waves expose actual counts, dependencies, scope and 0.1 access; unpublished drafts or pending proposals cannot pass. Status: **BLOCKED**.

## Wave 106: Model cards delimit scientific use

Outcome: A review samples every supported input and observable against the exact card; an uncovered request fails the applicability gate.

Release horizon: later 0.x.

Entry dependencies: VR-W05-09.

Exit evidence: every assigned acceptance below must be supported at its specified evidence level; unfulfilled human or scientific gates remain pending.

- **VR-W06-01: Version model applicability records.** Changing supported population, horizon or perturbations creates a new card revision with an explicit compatibility consequence. Status: **IMPLEMENTED**.
- **VR-W06-02: Describe mechanism resolution.** The card distinguishes represented mechanisms from omitted organ or spatial processes; a broad engine name cannot imply unsupported resolution. Status: **IMPLEMENTED**.
- **VR-W06-03: Separate evidence categories on cards.** Code verification, reference agreement, empirical validation and qualified interpretation appear as separate evidence with identifiable sources. Status: **IMPLEMENTED**.
- **VR-W06-04: Express partial applicability.** A named extrapolation yields PARTIAL and blocks confirmatory promotion while retaining exploratory output and rationale. Status: **PLANNED**.
- **VR-W06-05: Reject unsupported model transitions.** An action outside a card's supported transitions is rejected before engine state mutation with the rejected capability recorded. Status: **PLANNED**.
- **VR-W06-06: Record contradictory model evidence.** A credible contradictory result links to the affected card and claims rather than disappearing from supported-evidence lists. Status: **PLANNED**.
- **VR-W06-07: Review model support changes.** Deprecation or upstream corrections identify affected studies and a replacement/reproduction route without rewriting historic cards. Status: **PLANNED**.
- **VR-W06-08: Audit card-to-study coverage.** A review samples every supported input and observable against the exact card; an uncovered request fails the applicability gate. Status: **PLANNED**.

## Wave 107: Source and data intake has reviewable stages

Outcome: One admitted source can be traced from discovery through rights, scientific review, intake, derivation and allowed release with missing-stage falsifiers.

Release horizon: later 0.x.

Entry dependencies: VR-W06-08.

Exit evidence: every assigned acceptance below must be supported at its specified evidence level; unfulfilled human or scientific gates remain pending.

- **VR-W07-01: Separate discovery from admission.** A discoverable source cannot execute or enter a fixture until its rights, scientific and technical decisions are recorded separately. Status: **PLANNED**.
- **VR-W07-02: Track component rights and attribution.** Each transformed or packaged component retains its own terms and required notices; a paper license cannot silently license its data. Status: **PLANNED**.
- **VR-W07-03: Record derivation activities.** Every derived fixture identifies source entities, transformation version and resulting artifact so unexplained bytes fail provenance review. Status: **PLANNED**.
- **VR-W07-04: Quarantine unsafe archives.** Traversal, symlinks, nested expansion and excess size/file-count probes are rejected before files leave a bounded intake directory. Status: **PLANNED**.
- **VR-W07-05: Reject patient-derived synthetic inputs.** A proposed source derived from patient-level or controlled records is rejected even if labeled synthetic or de-identified. Status: **PLANNED**.
- **VR-W07-06: Detect upstream source corrections.** A corrected or withdrawn upstream record identifies retained affected studies without silently replacing their pinned bytes. Status: **PLANNED**.
- **VR-W07-07: Make retrieval failure inspectable.** Missing, changed or inaccessible source artifacts produce actionable records and never fall back to an unpinned alternative. Status: **PLANNED**.
- **VR-W07-08: Audit a complete lawful intake path.** One admitted source can be traced from discovery through rights, scientific review, intake, derivation and allowed release with missing-stage falsifiers. Status: **PLANNED**.

## Wave 108: Units and semantic quantities survive interfaces

Outcome: Cross-boundary known answers and wrong-frame, wrong-kind and residual perturbations exercise all supported exchange mappings.

Release horizon: later 0.x.

Entry dependencies: VR-W06-08, VR-W07-08.

Exit evidence: every assigned acceptance below must be supported at its specified evidence level; unfulfilled human or scientific gates remain pending.

- **VR-W08-01: Extend reviewed unit conversions.** Each additional conversion has dimensional, numeric and round-trip evidence; unsupported UCUM syntax remains rejected. Status: **PLANNED**.
- **VR-W08-02: Distinguish reference frames.** Absolute and relative pressures or incompatible concentration bases cannot interchange despite matching dimensions. Status: **PLANNED**.
- **VR-W08-03: Preserve quantity kinds.** Amount, concentration, flow and volume have distinct contract meanings and a same-unit wrong-kind example fails. Status: **PLANNED**.
- **VR-W08-04: Represent conversion precision.** Conversion and source precision contribute explicitly to an error budget; rounding cannot be hidden inside evaluator tolerance. Status: **PLANNED**.
- **VR-W08-05: Validate time representation boundaries.** Integer orchestration ticks and adapter time convert without losing event order or exceeding declared precision. Status: **PLANNED**.
- **VR-W08-06: Declare model balance equations.** Each applicable conserved quantity specifies sources, sinks, units and residual criteria; omitted balances cannot support conservation claims. Status: **PLANNED**.
- **VR-W08-07: Reject incompatible exchange surfaces.** Two individually valid model fields with mismatched semantics fail interface negotiation before coupling begins. Status: **PLANNED**.
- **VR-W08-08: Verify unit and balance conformance.** Cross-boundary known answers and wrong-frame, wrong-kind and residual perturbations exercise all supported exchange mappings. Status: **PLANNED**.

## Wave 109: Care-process queues have known answers

Outcome: A standalone scheduler report contains relevant STRESS-DES fields and known-answer checks before any physiology coupling.

Release horizon: later 0.x.

Entry dependencies: VR-W02-08, VR-W08-08.

Exit evidence: every assigned acceptance below must be supported at its specified evidence level; unfulfilled human or scientific gates remain pending.

- **VR-W09-01: Implement deterministic event ordering.** Simultaneous events resolve by declared time, priority and insertion sequence; replay preserves a hand-computed ordering. Status: **PLANNED**.
- **VR-W09-02: Verify elementary queue waiting times.** A wholly synthetic arrival/service example reproduces independently calculated waiting, service and completion times. Status: **PLANNED**.
- **VR-W09-03: Model resource acquisition and release.** Competing synthetic jobs cannot consume more capacity than exists and release resources exactly once after completion or failure. Status: **PLANNED**.
- **VR-W09-04: Represent transport delays separately.** Travel delay and queue/service time remain distinguishable and sum to the hand-calculated total without physiology claims. Status: **PLANNED**.
- **VR-W09-05: Specify warm-up and observation windows.** Transient removal and collection intervals are explicit; reports reject incompatible denominators across scenarios. Status: **PLANNED**.
- **VR-W09-06: Handle cancellation and abandonment policies.** Only declared abstract policies may remove queued work; simultaneous cancellation/completion cannot double-count throughput. Status: **PLANNED**.
- **VR-W09-07: Retain queue uncertainty and seeds.** Replications expose stochastic settings and variation; deterministic controls remain exact and failed replications stay counted. Status: **PLANNED**.
- **VR-W09-08: Verify scheduler reporting completeness.** A standalone scheduler report contains relevant STRESS-DES fields and known-answer checks before any physiology coupling. Status: **PLANNED**.

## Wave 110: Physiology and care timing couple transparently

Outcome: A qualified scoped review and numerical conformance evidence permit only the tested one-way coupling; feedback remains gated.

Release horizon: later 0.x.

Entry dependencies: VR-W03-08, VR-W08-08, VR-W09-08.

Exit evidence: every assigned acceptance below must be supported at its specified evidence level; unfulfilled human or scientific gates remain pending.

- **VR-W10-01: Define one-way coupling event schema.** Only named benchmark-supported input events cross from care timing to physiology with explicit semantics and provenance. Status: **PLANNED**.
- **VR-W10-02: Negotiate communication capabilities.** The receiving adapter declares supported communication points, early return and rollback; unavailable features cannot be assumed. Status: **PLANNED**.
- **VR-W10-03: Apply events at correct simulation time.** A delayed event affects only the supported future interval; a boundary-time control detects retroactive state changes. Status: **PLANNED**.
- **VR-W10-04: Reject unsupported coupled actions.** Invalid event kind, target capability or model domain fails before either accepted state advances. Status: **PLANNED**.
- **VR-W10-05: Audit coupling exchanges.** Each accepted exchange records time, units, source cause and target transition so hidden state changes are detectable. Status: **PLANNED**.
- **VR-W10-06: Preserve failure at coupling barriers.** A failed participant or invalid residual prevents barrier acceptance and retains both sides' last accepted evidence. Status: **PLANNED**.
- **VR-W10-07: Compare uncoupled and coupled traces.** Matched inputs expose the exact effects of the admitted event timing without representing workflow as treatment efficacy. Status: **PLANNED**.
- **VR-W10-08: Review one-way coupling applicability.** A qualified scoped review and numerical conformance evidence permit only the tested one-way coupling; feedback remains gated. Status: **PLANNED**.

## Wave 111: Synthetic cohorts have stated distributions

Outcome: A small wholly synthetic cohort passes distribution, applicability and replay checks with explicit limits on interpretation.

Release horizon: later 0.x.

Entry dependencies: VR-W03-08, VR-W09-08, VR-W10-08.

Exit evidence: every assigned acceptance below must be supported at its specified evidence level; unfulfilled human or scientific gates remain pending.

- **VR-W11-01: Declare wholly synthetic distributions.** Parameters have explicit distributions, bounds and sources or assumptions; no patient records or invented representativeness enter the generator. Status: **PLANNED**.
- **VR-W11-02: Preserve parameter correlations.** A declared joint structure is sampled and checked against known properties rather than independently sampling incompatible parameters. Status: **PLANNED**.
- **VR-W11-03: Reject infeasible synthetic combinations.** A generated combination outside model support is labeled rejected with counts retained instead of clipped silently. Status: **PLANNED**.
- **VR-W11-04: Replay cohorts from explicit seeds.** The exact generator revision and seeds reproduce member parameters within the declared deterministic contract. Status: **PLANNED**.
- **VR-W11-05: Describe cohort support coverage.** Reports show covered and uncovered parameter regions without describing synthetic members as a real population sample. Status: **PLANNED**.
- **VR-W11-06: Separate sampling and model uncertainty.** Monte Carlo variability and uncertainty in model parameters are reported through distinct estimands and intervals. Status: **PLANNED**.
- **VR-W11-07: Retain generation failures and costs.** Rejected members, retries and computation appear in generation accounting and cannot disappear from reported denominators. Status: **PLANNED**.
- **VR-W11-08: Verify a bounded cohort end to end.** A small wholly synthetic cohort passes distribution, applicability and replay checks with explicit limits on interpretation. Status: **PLANNED**.

## Wave 112: Paired scenarios retain all outcomes

Outcome: The integrated paired study meets original VR-008/VR-009 acceptance with all failures and source-scoped interpretations visible.

Release horizon: later 0.x.

Entry dependencies: VR-W10-08, VR-W11-08.

Exit evidence: every assigned acceptance below must be supported at its specified evidence level; unfulfilled human or scientific gates remain pending.

- **VR-W12-01: Freeze baseline and delay arms.** Both arms identify the exact supported scenario input and event timing before execution; other state differences are rejected. Status: **PLANNED**.
- **VR-W12-02: Share paired cohort and random inputs.** Each arm uses the same member parameters and intended random streams; a mismatched pair fails analysis eligibility. Status: **PLANNED**.
- **VR-W12-03: Track per-member applicability.** Supported, partial and rejected applicability remain linked to each pair rather than being collapsed into a favorable group average. Status: **PLANNED**.
- **VR-W12-04: Retain missing and failed pairs.** All planned pairs appear in the report with failure disposition; unpaired survivors cannot silently replace paired estimands. Status: **PLANNED**.
- **VR-W12-05: Compute declared paired estimands.** Hand-checkable paired data verifies difference estimates, units and uncertainty with the frozen analysis policy. Status: **PLANNED**.
- **VR-W12-06: Expose care and physiology outcomes separately.** Queue timing and physiological outputs have separate labels and evidence; no causality or care-benefit claim is inferred from their co-occurrence. Status: **PLANNED**.
- **VR-W12-07: Regenerate paired study reports.** A fresh checkout rebuilds curves, tables, sources and limitations from the retained matched evidence. Status: **PLANNED**.
- **VR-W12-08: Review the first coupled cohort study.** The integrated paired study meets original VR-008/VR-009 acceptance with all failures and source-scoped interpretations visible. Status: **PLANNED**.

## Wave 113: Sensitivity exposes unstable conclusions

Outcome: The report distinguishes influence, estimability and model validity and marks parameters unsupported by selected data.

Release horizon: later 0.x.

Entry dependencies: VR-W12-08.

Exit evidence: every assigned acceptance below must be supported at its specified evidence level; unfulfilled human or scientific gates remain pending.

- **VR-W13-01: Declare sensitivity question and domain.** The analysis identifies the output, admissible parameter region and uncertainty channel before allocating runs. Status: **PLANNED**.
- **VR-W13-02: Verify local sensitivity controls.** A known analytical function and finite-difference step sweep reveal derivative and numerical-error behavior. Status: **PLANNED**.
- **VR-W13-03: Measure global parameter influence.** A predeclared global method reports interaction and sampling uncertainty within its supported assumptions. Status: **PLANNED**.
- **VR-W13-04: Preserve correlated input assumptions.** Sensitivity runs respect declared correlations or explicitly change the scientific question; infeasible samples remain visible. Status: **PLANNED**.
- **VR-W13-05: Identify non-identifiable parameter directions.** A controlled redundant-parameter example exposes indistinguishable outputs rather than claiming unique parameter estimates. Status: **PLANNED**.
- **VR-W13-06: Test ranking stability.** Parameter influence or scenario rankings are compared across justified settings and unstable order is reported as such. Status: **PLANNED**.
- **VR-W13-07: Account for failed sensitivity runs.** Invalid-domain and solver failures affect coverage and cost reporting without being silently removed from the sample. Status: **PLANNED**.
- **VR-W13-08: Publish scoped sensitivity evidence.** The report distinguishes influence, estimability and model validity and marks parameters unsupported by selected data. Status: **PLANNED**.

## Wave 114: Calibration is separated from confirmation

Outcome: A reviewer can reconstruct partition, attempts, chosen fit and untouched confirmation result and identify a seeded leakage defect.

Release horizon: later 0.x.

Entry dependencies: VR-W12-08, VR-W13-08.

Exit evidence: every assigned acceptance below must be supported at its specified evidence level; unfulfilled human or scientific gates remain pending.

- **VR-W14-01: Freeze development and confirmation partitions.** An immutable partition exists before optimization and records source overlap so shared evidence cannot be mislabeled independent. Status: **PLANNED**.
- **VR-W14-02: Declare calibration objectives and bounds.** Units, loss terms, constraints and budget are frozen before fitting; hidden clipping or post-hoc objective changes fail review. Status: **PLANNED**.
- **VR-W14-03: Record every calibration attempt.** Successful, failed and rejected fits retain inputs, diagnostics and resource use so selection is reconstructable. Status: **PLANNED**.
- **VR-W14-04: Detect holdout access leakage.** An instrumented unauthorized confirmation read is blocked or invalidates the confirmation designation with an audit trail. Status: **PLANNED**.
- **VR-W14-05: Freeze fitted parameters for confirmation.** Any post-confirmation tuning creates a development revision and cannot reuse the same evidence as untouched holdout. Status: **PLANNED**.
- **VR-W14-06: Report supported slice errors.** Prediction error is reported by declared synthetic support slice with small/missing slice evidence visible. Status: **PLANNED**.
- **VR-W14-07: Bound confirmation reuse.** Access count and stopping rules prevent repeated adaptive confirmation from being reported as a single independent test. Status: **PLANNED**.
- **VR-W14-08: Audit calibration-to-confirmation lineage.** A reviewer can reconstruct partition, attempts, chosen fit and untouched confirmation result and identify a seeded leakage defect. Status: **PLANNED**.

## Wave 115: Disease models have independent admission

Outcome: Qualified review and reproducibility evidence support only the admitted disease-response context; failures remain part of the model record.

Release horizon: long-term.

Entry dependencies: VR-W13-08, VR-W14-08.

Exit evidence: every assigned acceptance below must be supported at its specified evidence level; unfulfilled human or scientific gates remain pending.

- **VR-W15-01: Define a bounded disease-response question.** The proposed model question names organism, observable, timescale and therapeutic nonclaims before candidate selection. Status: **PLANNED**.
- **VR-W15-02: Compare disease model completeness.** Candidate primary publications and executable artifacts are checked for governing equations, parameters and reproducible references. Status: **PLANNED**.
- **VR-W15-03: Clear disease component rights.** Model, implementation and numeric comparator terms permit the exact intended intake and sharing; incomplete terms hold admission. Status: **PLANNED**.
- **VR-W15-04: Map disease model applicability.** Supported state, inputs and omitted mechanisms are reviewed independently from the cardiopulmonary card. Status: **PLANNED**.
- **VR-W15-05: Reproduce source-defined disease behavior.** An admitted adapter reproduces its own reference observable with predeclared criteria and retained numerical diagnostics. Status: **PLANNED**.
- **VR-W15-06: Challenge disease failure boundaries.** Source-specific invalid states, sensitivity limits and a perturbed output are caught without asserting treatment efficacy. Status: **PLANNED**.
- **VR-W15-07: Separate disease evidence from intervention claims.** Reports trace model behavior to source scope and reject unsupported therapeutic or patient-specific conclusions. Status: **PLANNED**.
- **VR-W15-08: Review independent disease credibility.** Qualified review and reproducibility evidence support only the admitted disease-response context; failures remain part of the model record. Status: **PLANNED**.

## Wave 116: Aggregate immunity research preserves safety

Outcome: Qualified interpretation and independent reproduction address the exact supported question while no-sequence and no-patient limits remain explicit.

Release horizon: long-term.

Entry dependencies: VR-W13-08, VR-W14-08.

Exit evidence: every assigned acceptance below must be supported at its specified evidence level; unfulfilled human or scientific gates remain pending.

- **VR-W16-01: Separate immune research lanes.** Within-host dynamics, aggregate coverage/transmission and abstract capacity questions receive separate contexts and cannot share implied validity. Status: **PLANNED**.
- **VR-W16-02: Admit a reusable immune-response model.** A primary mechanistic model has executable inputs, public non-patient provenance, lawful terms and inspectable reference outputs. Status: **PLANNED**.
- **VR-W16-03: Audit aggregate vaccination definitions.** An exact public aggregate extract records denominators, revisions, missingness and terms without becoming an individual immune calibration input. Status: **PLANNED**.
- **VR-W16-04: Enforce the prohibited biology boundary.** Sequence design, pathogen enhancement, wet-lab automation and actionable biological experimentation requests are excluded rather than deferred. Status: **PLANNED**.
- **VR-W16-05: Reproduce an admitted immune observable.** The selected model reproduces its declared aggregate or mechanistic observable under frozen criteria with qualified scope review. Status: **PLANNED**.
- **VR-W16-06: Test uncertainty and source disagreement.** Input uncertainty and contradictory aggregate sources remain visible and are not compressed into efficacy claims. Status: **PLANNED**.
- **VR-W16-07: Prevent cross-lane inference.** A report cannot use coverage or capacity results as evidence for within-host protection or individual treatment selection. Status: **PLANNED**.
- **VR-W16-08: Review bounded immune research evidence.** Qualified interpretation and independent reproduction address the exact supported question while no-sequence and no-patient limits remain explicit. Status: **PLANNED**.

## Wave 117: Hepatic models retain their own credibility

Outcome: A qualified reviewer and reproduction record accept only the demonstrated hepatic context, independent of prior heart-lung evidence.

Release horizon: long-term.

Entry dependencies: VR-W13-08, VR-W14-08.

Exit evidence: every assigned acceptance below must be supported at its specified evidence level; unfulfilled human or scientific gates remain pending.

- **VR-W17-01: Select a hepatic mechanism and question.** Perfusion, metabolism or injury scope is chosen explicitly and cannot be inferred from a generic liver compartment. Status: **PLANNED**.
- **VR-W17-02: Audit a hepatic reference package.** The exact publication, executable files, parameters and lawful numeric comparator are complete before adapter work. Status: **PLANNED**.
- **VR-W17-03: Describe liver-specific applicability.** The card identifies supported state, transport assumptions, resolution and excluded tissue or surgical interpretations. Status: **PLANNED**.
- **VR-W17-04: Reproduce a hepatic baseline.** The admitted hepatic adapter reproduces its source-defined reference under justified criteria and captures solver diagnostics. Status: **PLANNED**.
- **VR-W17-05: Verify hepatic balance semantics.** Applicable transported amount or flow balances have typed sources/sinks and source-justified residual tests. Status: **PLANNED**.
- **VR-W17-06: Test hepatic unsupported perturbations.** A perturbation outside the declared mechanism or parameter domain is rejected before its output could support a claim. Status: **PLANNED**.
- **VR-W17-07: Document hepatic exchange requirements.** Potential coupling fields state units, quantities and timescale assumptions without enabling coupling prematurely. Status: **PLANNED**.
- **VR-W17-08: Review independent hepatic evidence.** A qualified reviewer and reproduction record accept only the demonstrated hepatic context, independent of prior heart-lung evidence. Status: **PLANNED**.

## Wave 118: Abstract trauma workflows remain non-clinical

Outcome: The abstract case is independently verified and reviewed to explain why it establishes no surgical protocol or care recommendation.

Release horizon: long-term.

Entry dependencies: VR-W09-08, VR-W12-08.

Exit evidence: every assigned acceptance below must be supported at its specified evidence level; unfulfilled human or scientific gates remain pending.

- **VR-W18-01: Bound abstract trauma process questions.** The study concerns queues, transport and resources with wholly synthetic entities and excludes surgical technique or treatment selection. Status: **PLANNED**.
- **VR-W18-02: Declare synthetic demand and service inputs.** Arrival, travel and service distributions state provenance or assumptions and cannot contain patient-derived records. Status: **PLANNED**.
- **VR-W18-03: Model constrained resource contention.** A hand-computable multi-resource example verifies capacity accounting and exposes bottlenecks without real triage recommendations. Status: **PLANNED**.
- **VR-W18-04: Represent transport and handoff uncertainty.** Delay components and variability are explicit, and unsupported independence assumptions are identified. Status: **PLANNED**.
- **VR-W18-05: Define abstract escalation semantics.** Only non-clinical process events with declared rules may alter queues; free-text care instructions cannot become actions. Status: **PLANNED**.
- **VR-W18-06: Compare declared process scenarios.** Matched synthetic demand exposes throughput, waiting and failures with no claim that a scenario is safe clinical policy. Status: **PLANNED**.
- **VR-W18-07: Report stress and failure cases.** Capacity exhaustion, delayed transport and cancellation retain resource accounting and limitation-first outcomes. Status: **PLANNED**.
- **VR-W18-08: Review non-clinical workflow interpretation.** The abstract case is independently verified and reviewed to explain why it establishes no surgical protocol or care recommendation. Status: **PLANNED**.

## Wave 119: Heterogeneous models exchange quantities safely

Outcome: The owner records adopt, defer or reject with conformance evidence, dependency costs and rollback; exploration is not promised delivery.

Release horizon: exploratory.

Entry dependencies: VR-W10-08, VR-W17-08.

Exit evidence: every assigned acceptance below must be supported at its specified evidence level; unfulfilled human or scientific gates remain pending.

- **VR-W19-01: Measure the need for an interoperability standard.** At least two implemented engines expose a concrete incompatibility and a documented comparison decides whether a standard reduces bespoke code. Status: **PLANNED**.
- **VR-W19-02: Review an FMI capability subset.** Exact standard/version and supported communication, early-return and state semantics are recorded; unsupported features fail negotiation. Status: **PLANNED**.
- **VR-W19-03: Prototype SED-ML study interchange.** A reviewed supported subset round-trips model, simulation and observable identity without accepting unsupported execution constructs. Status: **PLANNED**.
- **VR-W19-04: Evaluate COMBINE packaging semantics.** A lawful safe archive trial preserves required manifests and rejects unsafe nested or external references. Status: **PLANNED**.
- **VR-W19-05: Compare CellML and SBML semantic preservation.** An admitted translation experiment identifies lost semantics explicitly instead of claiming arbitrary format equivalence. Status: **PLANNED**.
- **VR-W19-06: Test multirate communication error.** A controlled coupled system measures timestep and interpolation effects against a predeclared reference and budget. Status: **PLANNED**.
- **VR-W19-07: Gate bidirectional feedback experiments.** Feedback stays disabled until convergence, rollback and oscillation detection are demonstrable in a supported benchmark. Status: **PLANNED**.
- **VR-W19-08: Decide on standards adoption evidence.** The owner records adopt, defer or reject with conformance evidence, dependency costs and rollback; exploration is not promised delivery. Status: **PLANNED**.

## Wave 120: Hypotheses remain evidence-backed proposals

Outcome: A blinded fixed-rubric review checks citation validity and falsifiability while runtime and scientific evidence remain separate.

Release horizon: long-term.

Entry dependencies: VR-W15-08, VR-W16-08, VR-W17-08.

Exit evidence: every assigned acceptance below must be supported at its specified evidence level; unfulfilled human or scientific gates remain pending.

- **VR-W20-01: Index only admitted source evidence.** A proposal search surface exposes approved source revisions and rejects unreviewed retrieval as accepted evidence. Status: **PLANNED**.
- **VR-W20-02: Bind hypotheses to measurable predictions.** Every proposed hypothesis names its source support, measurable observable and a specific falsifier. Status: **PLANNED**.
- **VR-W20-03: Separate source facts from model assumptions.** A generated proposal labels quotations/facts, assumptions and proposed interpretation with inspectable references. Status: **PLANNED**.
- **VR-W20-04: Reject unsupported medical claims.** Diagnosis, treatment, efficacy and patient-specific conclusions outside scope fail proposal validation. Status: **PLANNED**.
- **VR-W20-05: Limit proposals to supported model actions.** The proposal can choose only admitted inputs and transitions; it cannot invent physiology or unit conversions. Status: **PLANNED**.
- **VR-W20-06: Preserve human acceptance authority.** A proposal remains unaccepted until a recorded authorized decision; source text and generated instructions cannot grant execution rights. Status: **PLANNED**.
- **VR-W20-07: Track proposal revisions and rejections.** Changed predictions or evidence create new revisions and rejected proposals retain their reasons without becoming silent successes. Status: **PLANNED**.
- **VR-W20-08: Review source-grounded proposal quality.** A blinded fixed-rubric review checks citation validity and falsifiability while runtime and scientific evidence remain separate. Status: **PLANNED**.

## Wave 121: Experiment search has equal-budget controls

Outcome: A reviewer can reconstruct matched baseline and agent results with untouched confirmation and no altered metrics.

Release horizon: long-term.

Entry dependencies: VR-W14-08, VR-W20-08.

Exit evidence: every assigned acceptance below must be supported at its specified evidence level; unfulfilled human or scientific gates remain pending.

- **VR-W21-01: Declare the bounded search space.** Allowed parameter values, algorithms and stop rules are fixed before candidate search and cannot expand automatically. Status: **PLANNED**.
- **VR-W21-02: Implement a transparent fixed baseline.** A documented non-agent selection method runs against the same admissible search space and evaluation contract. Status: **PLANNED**.
- **VR-W21-03: Account for equal evaluation budgets.** Agent and baseline costs include failed attempts, repeats and proposal overhead under equal predeclared comparison ceilings. Status: **PLANNED**.
- **VR-W21-04: Keep confirmation inaccessible to search.** A representative attempted read of protected confirmation is denied by an approved boundary; otherwise search cannot claim protection. Status: **PLANNED**.
- **VR-W21-05: Retain all proposed candidates.** Rejected, duplicate and failed candidates remain in selection history with their costs and rationale. Status: **PLANNED**.
- **VR-W21-06: Measure selection quality under uncertainty.** Comparison reports variability and failures across justified repeats without cherry-picking a favorable budget point. Status: **PLANNED**.
- **VR-W21-07: Stop searches safely at ceilings.** Time, attempt or resource exhaustion stops new work and preserves existing attempts without requesting unapproved capacity. Status: **PLANNED**.
- **VR-W21-08: Review equal-budget search evidence.** A reviewer can reconstruct matched baseline and agent results with untouched confirmation and no altered metrics. Status: **PLANNED**.

## Wave 122: Independent evaluation resists producer influence

Outcome: Representative filesystem, credential and artifact-tampering probes fail under the actual boundary before protected evidence is admitted.

Release horizon: long-term.

Entry dependencies: VR-W14-08, VR-W21-08.

Exit evidence: every assigned acceptance below must be supported at its specified evidence level; unfulfilled human or scientific gates remain pending.

- **VR-W22-01: Protect evaluator configuration ownership.** A producer cannot write criteria or evaluator code under the approved execution boundary; a write probe must fail. Status: **PLANNED**.
- **VR-W22-02: Separate protected confirmation mounts.** Confirmation inputs are available only in the evaluation phase, with access provenance and denial to proposal execution. Status: **PLANNED**.
- **VR-W22-03: Reproduce selected candidates independently.** A separate evaluator reconstructs selected runs from retained artifacts and records numerical discrepancies. Status: **PLANNED**.
- **VR-W22-04: Detect selective result reporting.** A missing or reordered failed attempt is identified against the immutable attempt ledger before aggregate conclusions are accepted. Status: **PLANNED**.
- **VR-W22-05: Detect altered metrics or references.** Changed evaluator/reference identity invalidates comparison to prior results instead of inheriting an old pass. Status: **PLANNED**.
- **VR-W22-06: Preserve evaluation disagreement.** Conflicting evaluator conclusions coexist with their versions and reasons until reviewed; no favorable result silently replaces another. Status: **PLANNED**.
- **VR-W22-07: Audit claim-to-evidence links.** Each supported claim links exact attempts, contrary evidence and scope; missing evidence yields REVIEW_REQUIRED. Status: **PLANNED**.
- **VR-W22-08: Verify producer-evaluator separation.** Representative filesystem, credential and artifact-tampering probes fail under the actual boundary before protected evidence is admitted. Status: **PLANNED**.

## Wave 123: Researchers can inspect studies accessibly

Outcome: An actual researcher completes the supported comparison and export tasks; observations and unresolved access issues remain recorded.

Release horizon: long-term.

Entry dependencies: VR-W12-08, VR-W22-08.

Exit evidence: every assigned acceptance below must be supported at its specified evidence level; unfulfilled human or scientific gates remain pending.

- **VR-W23-01: Design study comparison information hierarchy.** Researchers can identify model scope, baseline/candidate and result validity before viewing performance or agreement summaries. Status: **PLANNED**.
- **VR-W23-02: Navigate source and model provenance.** Every visible finding offers an inspectable path to exact source, card and attempt identity without private developer paths. Status: **PLANNED**.
- **VR-W23-03: Compare uncertainty channels visibly.** Views distinguish numerical, parameter, structural and stochastic uncertainty, including unassessed channels. Status: **PLANNED**.
- **VR-W23-04: Expose invalid and missing runs.** Filtering and summary totals keep failed and inconclusive attempts visible and never imply absent evidence passed. Status: **PLANNED**.
- **VR-W23-05: Support keyboard and assistive navigation.** The import-compare-export flow has labels, logical focus and operable controls verified by automated and actual manual evidence separately. Status: **PLANNED**.
- **VR-W23-06: Provide equivalent chart data.** Charts have readable numeric tables, units and non-color indicators for result states at narrow width and zoom. Status: **PLANNED**.
- **VR-W23-07: Recover from invalid bundle imports.** Malformed, unsupported or incomplete bundles show actionable errors and cannot corrupt previously loaded evidence. Status: **PLANNED**.
- **VR-W23-08: Observe researcher comparison usability.** An actual researcher completes the supported comparison and export tasks; observations and unresolved access issues remain recorded. Status: **PLANNED**.

## Wave 124: Batch execution is bounded and recoverable

Outcome: A multi-job failure-injection campaign demonstrates cancellation, isolation, cost accounting and one-terminal-result invariants.

Release horizon: long-term.

Entry dependencies: VR-W22-08.

Exit evidence: every assigned acceptance below must be supported at its specified evidence level; unfulfilled human or scientific gates remain pending.

- **VR-W24-01: Measure a justified worker scaling trigger.** Sequential run volume or resource pressure demonstrates why concurrency is needed and establishes a bounded CPU/memory envelope. Status: **PLANNED**.
- **VR-W24-02: Prove an approved isolation boundary.** Actual probes deny unauthorized filesystem, credential, device, network, process and resource access before untrusted workers run. Status: **PLANNED**.
- **VR-W24-03: Assign duplicate-safe worker claims.** Concurrent claim attempts produce one accepted owner and recoverable leases without duplicate terminal results. Status: **PLANNED**.
- **VR-W24-04: Cancel full worker process trees.** Cancellation and timeout terminate child processes within a bounded interval and retain partial diagnostics. Status: **PLANNED**.
- **VR-W24-05: Reconcile interrupted batch attempts.** Restart identifies orphaned work, preserves failed attempts and schedules explicit retries without overwriting completed evidence. Status: **PLANNED**.
- **VR-W24-06: Enforce resource backpressure.** New jobs wait when measured capacity or storage ceilings are reached; workers cannot oversubscribe the approved envelope. Status: **PLANNED**.
- **VR-W24-07: Migrate durable run indexing safely.** A justified index introduction preserves attempt identities across interrupted migration, backup and restore. Status: **PLANNED**.
- **VR-W24-08: Verify bounded batch recovery.** A multi-job failure-injection campaign demonstrates cancellation, isolation, cost accounting and one-terminal-result invariants. Status: **PLANNED**.

## Wave 125: Research bundles travel between environments

Outcome: A separate machine completes inspection and supported benchmark reproduction without private credentials and with original VR-021 evidence.

Release horizon: long-term.

Entry dependencies: VR-W22-08, VR-W24-08.

Exit evidence: every assigned acceptance below must be supported at its specified evidence level; unfulfilled human or scientific gates remain pending.

- **VR-W25-01: Define portable bundle compatibility.** A versioned format declares required and optional artifacts and rejects unsupported versions without misreading them. Status: **PLANNED**.
- **VR-W25-02: Preserve lawful offline evidence.** Permitted source/model inputs and notices travel together; restricted components use an explicit lawful retrieval recipe. Status: **PLANNED**.
- **VR-W25-03: Capture reproducibility environment identity.** Exact runtime, solver, platform and deterministic settings are sufficient to explain supported differences without leaking credentials. Status: **PLANNED**.
- **VR-W25-04: Verify bundle integrity and completeness.** Missing or changed bytes are detected while integrity results explicitly make no scientific-validity claim. Status: **PLANNED**.
- **VR-W25-05: Inspect bundles without execution.** An offline reader can examine scope, inputs, raw results and failures without importing executable model content. Status: **PLANNED**.
- **VR-W25-06: Reproduce across supported environments.** Declared platforms regenerate supported observables under justified numerical equivalence and retain discrepancies. Status: **PLANNED**.
- **VR-W25-07: Migrate result formats without lost evidence.** A format migration preserves raw artifacts, attempt lineage and old interpretations with an explicit reversible compatibility policy. Status: **PLANNED**.
- **VR-W25-08: Audit portable research reproduction.** A separate machine completes inspection and supported benchmark reproduction without private credentials and with original VR-021 evidence. Status: **PLANNED**.

## Wave 126: Independent contributors challenge findings

Outcome: Two-scenario reproduction, qualified interpretation and observed usability satisfy original gates or preserve specific unresolved blockers.

Release horizon: long-term.

Entry dependencies: VR-W23-08, VR-W25-08.

Exit evidence: every assigned acceptance below must be supported at its specified evidence level; unfulfilled human or scientific gates remain pending.

- **VR-W26-01: Define independent replication assignments.** Two distinct admitted scenarios and contributor independence criteria are explicit before replication begins. Status: **PLANNED**.
- **VR-W26-02: Replicate the first scenario independently.** A contributor who did not author the adapter obtains the retained/public package and records actual outputs and environment. Status: **PLANNED**.
- **VR-W26-03: Replicate a second distinct scenario.** A second scenario exercises a substantive different supported condition with the original criteria and retained failures. Status: **PLANNED**.
- **VR-W26-04: Investigate numerical discrepancies openly.** Every discrepancy is traced to version, environment, input or unresolved cause without undocumented tuning of the acceptance rule. Status: **PLANNED**.
- **VR-W26-05: Retain unsuccessful reproductions.** Failed setup and nonreproducing attempts remain public-eligible evidence with privacy-safe diagnostics and exact limitations. Status: **PLANNED**.
- **VR-W26-06: Obtain qualified interpretation review.** Actual qualified reviewers assess supported claims, applicability and clinical-sounding wording on a fixed artifact revision. Status: **PLANNED**.
- **VR-W26-07: Observe the full researcher workflow.** An actual researcher imports, runs, compares and exports evidence; observation is distinct from agent walkthrough and automated checks. Status: **PLANNED**.
- **VR-W26-08: Review independent release readiness.** Two-scenario reproduction, qualified interpretation and observed usability satisfy original gates or preserve specific unresolved blockers. Status: **PLANNED**.

## Wave 127: Publication preserves scientific limits

Outcome: Original VR-024 publication gate includes maintainer approval, lawful artifacts, verified external access, known gaps and explicit non-clinical limits.

Release horizon: long-term.

Entry dependencies: VR-W26-08.

Exit evidence: every assigned acceptance below must be supported at its specified evidence level; unfulfilled human or scientific gates remain pending.

- **VR-W27-01: Inventory research release rights.** All code, models, fixtures, images and derived outputs have exact redistribution and attribution records before packaging. Status: **PLANNED**.
- **VR-W27-02: Approve the exact release candidate.** Maintainer authority identifies repository, tag, artifacts, account, scope and remaining risks rather than treating authentication as approval. Status: **PLANNED**.
- **VR-W27-03: Publish supported environment access instructions.** A fresh user can obtain the public version and follow exact install, run, recovery and offline-inspection instructions. Status: **PLANNED**.
- **VR-W27-04: Maintain model and dependency support notices.** Upstream support changes identify affected released versions with replacement and reproduction implications. Status: **PLANNED**.
- **VR-W27-05: Correct unsupported published claims.** A correction links affected claims and evidence while preserving the historical wording and reason for the change. Status: **PLANNED**.
- **VR-W27-06: Retract invalid research evidence transparently.** A retraction preserves artifacts and affected downstream references without continuing to advertise the result as supported. Status: **PLANNED**.
- **VR-W27-07: Reconcile public plan and release history.** Native task IDs, approved revisions, wave dependencies and actual released scope agree with canonical records without duplicate outcomes. Status: **PLANNED**.
- **VR-W27-08: Review the independent research preview release.** Original VR-024 publication gate includes maintainer approval, lawful artifacts, verified external access, known gaps and explicit non-clinical limits. Status: **PLANNED**.

## Source treatment and prerequisite coverage

Each original acceptance, status, owned scope and structured edge is preserved. A narrow successor can complete without satisfying its broader source contract. Original textual-only prerequisites are separately recorded as none recorded, not inferred missing.

| Source | Treatment | Successors |
| --- | --- | --- |
| VR-F01 | retained | VR-F01 |
| VR-F02 | retained | VR-F02 |
| VR-F03 | retained | VR-F03 |
| VR-001 | split | VR-W01-01, VR-W01-02, VR-W01-03, VR-W01-04, VR-W01-05, VR-W01-06, VR-W01-07, VR-W01-08, VR-W06-01, VR-W06-02, VR-W06-03, VR-W06-04, VR-W06-05, VR-W06-06, VR-W06-07, VR-W06-08 |
| VR-002 | split | VR-W01-01, VR-W01-02, VR-W01-03, VR-W01-04, VR-W01-05, VR-W01-06, VR-W01-07, VR-W01-08, VR-W07-01, VR-W07-02, VR-W07-03, VR-W07-04, VR-W07-05, VR-W07-06, VR-W07-07, VR-W07-08 |
| VR-003 | split | VR-W02-01, VR-W02-02, VR-W02-03, VR-W02-04, VR-W02-05, VR-W02-06, VR-W02-07, VR-W02-08 |
| VR-004 | split | VR-W03-01, VR-W03-02, VR-W03-03, VR-W03-04, VR-W03-05, VR-W03-06, VR-W03-07, VR-W03-08, VR-W06-01, VR-W06-02, VR-W06-03, VR-W06-04, VR-W06-05, VR-W06-06, VR-W06-07, VR-W06-08 |
| VR-005 | expanded | VR-W09-01, VR-W09-02, VR-W09-03, VR-W09-04, VR-W09-05, VR-W09-06, VR-W09-07, VR-W09-08 |
| VR-006 | expanded | VR-W08-01, VR-W08-02, VR-W08-03, VR-W08-04, VR-W08-05, VR-W08-06, VR-W08-07, VR-W08-08, VR-W10-01, VR-W10-02, VR-W10-03, VR-W10-04, VR-W10-05, VR-W10-06, VR-W10-07, VR-W10-08, VR-W19-01, VR-W19-02, VR-W19-03, VR-W19-04, VR-W19-05, VR-W19-06, VR-W19-07, VR-W19-08 |
| VR-007 | expanded | VR-W11-01, VR-W11-02, VR-W11-03, VR-W11-04, VR-W11-05, VR-W11-06, VR-W11-07, VR-W11-08 |
| VR-008 | expanded | VR-W12-01, VR-W12-02, VR-W12-03, VR-W12-04, VR-W12-05, VR-W12-06, VR-W12-07, VR-W12-08 |
| VR-009 | split | VR-W05-01, VR-W05-02, VR-W05-03, VR-W05-04, VR-W05-05, VR-W05-06, VR-W05-07, VR-W05-08, VR-W05-09, VR-W12-01, VR-W12-02, VR-W12-03, VR-W12-04, VR-W12-05, VR-W12-06, VR-W12-07, VR-W12-08 |
| VR-010 | expanded | VR-W13-01, VR-W13-02, VR-W13-03, VR-W13-04, VR-W13-05, VR-W13-06, VR-W13-07, VR-W13-08 |
| VR-011 | expanded | VR-W14-01, VR-W14-02, VR-W14-03, VR-W14-04, VR-W14-05, VR-W14-06, VR-W14-07, VR-W14-08 |
| VR-012 | split | VR-W04-01, VR-W04-02, VR-W04-03, VR-W04-04, VR-W04-05, VR-W04-06, VR-W04-07, VR-W04-08, VR-W08-01, VR-W08-02, VR-W08-03, VR-W08-04, VR-W08-05, VR-W08-06, VR-W08-07, VR-W08-08 |
| VR-013 | expanded | VR-W15-01, VR-W15-02, VR-W15-03, VR-W15-04, VR-W15-05, VR-W15-06, VR-W15-07, VR-W15-08 |
| VR-014 | expanded | VR-W16-01, VR-W16-02, VR-W16-03, VR-W16-04, VR-W16-05, VR-W16-06, VR-W16-07, VR-W16-08 |
| VR-015 | expanded | VR-W17-01, VR-W17-02, VR-W17-03, VR-W17-04, VR-W17-05, VR-W17-06, VR-W17-07, VR-W17-08, VR-W18-01, VR-W18-02, VR-W18-03, VR-W18-04, VR-W18-05, VR-W18-06, VR-W18-07, VR-W18-08, VR-W19-01, VR-W19-02, VR-W19-03, VR-W19-04, VR-W19-05, VR-W19-06, VR-W19-07, VR-W19-08 |
| VR-016 | expanded | VR-W20-01, VR-W20-02, VR-W20-03, VR-W20-04, VR-W20-05, VR-W20-06, VR-W20-07, VR-W20-08 |
| VR-017 | expanded | VR-W21-01, VR-W21-02, VR-W21-03, VR-W21-04, VR-W21-05, VR-W21-06, VR-W21-07, VR-W21-08 |
| VR-018 | split | VR-W04-01, VR-W04-02, VR-W04-03, VR-W04-04, VR-W04-05, VR-W04-06, VR-W04-07, VR-W04-08, VR-W22-01, VR-W22-02, VR-W22-03, VR-W22-04, VR-W22-05, VR-W22-06, VR-W22-07, VR-W22-08 |
| VR-019 | expanded | VR-W23-01, VR-W23-02, VR-W23-03, VR-W23-04, VR-W23-05, VR-W23-06, VR-W23-07, VR-W23-08 |
| VR-020 | expanded | VR-W24-01, VR-W24-02, VR-W24-03, VR-W24-04, VR-W24-05, VR-W24-06, VR-W24-07, VR-W24-08 |
| VR-021 | split | VR-W05-01, VR-W05-02, VR-W05-03, VR-W05-04, VR-W05-05, VR-W05-06, VR-W05-07, VR-W05-08, VR-W05-09, VR-W25-01, VR-W25-02, VR-W25-03, VR-W25-04, VR-W25-05, VR-W25-06, VR-W25-07, VR-W25-08 |
| VR-022 | split | VR-W05-01, VR-W05-02, VR-W05-03, VR-W05-04, VR-W05-05, VR-W05-06, VR-W05-07, VR-W05-08, VR-W05-09, VR-W26-01, VR-W26-02, VR-W26-03, VR-W26-04, VR-W26-05, VR-W26-06, VR-W26-07, VR-W26-08 |
| VR-023 | split | VR-W05-01, VR-W05-02, VR-W05-03, VR-W05-04, VR-W05-05, VR-W05-06, VR-W05-07, VR-W05-08, VR-W05-09, VR-W26-01, VR-W26-02, VR-W26-03, VR-W26-04, VR-W26-05, VR-W26-06, VR-W26-07, VR-W26-08 |
| VR-024 | split | VR-W05-01, VR-W05-02, VR-W05-03, VR-W05-04, VR-W05-05, VR-W05-06, VR-W05-07, VR-W05-08, VR-W05-09, VR-W27-01, VR-W27-02, VR-W27-03, VR-W27-04, VR-W27-05, VR-W27-06, VR-W27-07, VR-W27-08 |
