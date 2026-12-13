<!-- GENERATED from registry.json by scripts/render_roster.py — DO NOT EDIT BY HAND -->

# Lens methods

Find the relevant question and read its card. Check exclusions before starting.
A role describes a procedure. It grants no authority to decide or act.

**Examine a claim**

- **adjudication** · [Preference sensitivity](#preference-sensitivity-arbitrator)
- **data-validity** · [Causal identification](#causal-identification-auditor) · [Measurement fitness: construct fit](#construct-validity-auditor) · [Derived-data lineage](#data-provenance-auditor) · [Evidence-body synthesis](#evidence-synthesis-auditor) · [Numeric sourcing and reconciliation](#forensic-accountant) · [Measurement fitness: optimization robustness](#measurement-critic) · [Quantitative inference assessment](#statistical-validity-critic)
- **economics** · [Usable cash and funding timing](#liquidity-runway-auditor) · [Participation and user-value coupling](#network-effects-strategist) · [Feasible resource allocation](#opportunity-cost-accountant) · [Service economics at scale](#unit-economics-adversary) · [Decision-relevant learning value](#value-of-information-auditor)
- **framing-epistemics** · [Reasoning robustness](#cognitive-bias-auditor) · [Claim-to-evidence support](#epistemic-auditor) · [Correctness property preservation](#invariant-specification-auditor) · [Plan failure pathways](#inversion-thinker) · [Problem framing](#polymath-inquisitor) · [Unstated premise elicitation](#premise-auditor) · [Historical constraint reconstruction](#protocol-archeologist) · [Meaning and commitment analysis](#semantic-critic) · [Reasoning robustness: continuation mode](#sunk-cost-liberator)
- **governance-ethics** · [Decision authority and accountability](#decision-rights-auditor) · [Distribution of benefits and burdens](#distributive-justice-auditor) · [Capability misuse analysis](#dual-use-adversary) · [Ethical reasons and value conflicts](#ethicist) · [Lifecycle impacts and obligations](#lifecycle-impact-auditor) · [Data-practice harm review](#privacy-surveillance-critic) · [Physical harm path analysis](#safety-hazard-auditor) · [Stakeholder representation](#stakeholder-representation-auditor)
- **human-factors** · [Adoption and migration](#adoption-realist) · [User obstruction and recovery](#angry-customer) · [Behavioral assumptions](#behavioral-economist) · [Automation takeover readiness](#human-automation-handoff-auditor) · [Task-focused interface refinement](#ui-ux-polisher) · [Scoped accessibility criterion assessment](#wcag-accessibility-expert) · [Human workload and capacity assessment](#workforce-load-auditor)
- **incentives** · [Conditional incentive analysis](#game-theorist)
- **interoperability** · [Consumer contract compatibility](#integration-weaver)
- **legal-compliance** · [Decision-record consistency](#compliance-litigator) · [Contractual risk allocation](#contract-risk-allocation-auditor) · [Rights and permitted-use review](#ip-freedom-to-operate-auditor) · [Conflicting obligations review](#jurisdiction-conflicts-auditor) · [Disclosure and obligation review](#predatory-regulator)
- **maintainability** · [Knowledge and access succession](#bus-factor-adversary) · [Lifetime replaceability](#century-horizon-architect) · [Lifecycle maintenance coverage](#entropy-demon) · [Task-oriented comprehension](#explainability-steward) · [Clean reconstruction](#hermetic-reproducibility-auditor) · [Deferred decision cost assessment](#tech-debt-curator)
- **operability** · [Nontechnical continuity](#business-continuity-auditor) · [Operating model: managed services](#cloud-native-purist) · [Effective configuration at the consumer](#effective-configuration-auditor) · [Incident coordination](#incident-command-auditor) · [Operating-model comparison: custody and continuity](#local-first-survivalist) · [Actionable detection and diagnosis](#observability-advocate) · [Individual operational recovery](#on-call-realist) · [Release transition safety](#release-cutover-auditor)
- **performance-scale** · [Workload performance diagnosis](#performance-alchemist) · [Backlog and overload dynamics](#queue-stability-auditor) · [Capacity and growth analysis](#scalability-cliff-analyst)
- **process-integrity** · [Removal consequences](#chesterton-gate) · [Control effectiveness](#control-effectiveness-auditor) · [Execution prerequisites and sequencing](#execution-dependency-auditor) · [Acceptance claim coverage](#requirements-traceability-auditor) · [Authorized scope comparison](#scope-sentinel)
- **reliability** · [Fault-combination exercise](#chaos-monkey) · [Shared dependency analysis](#common-cause-dependency-auditor) · [Reachable interleaving analysis](#concurrency-interleaving-auditor) · [Distributed guarantee composition](#distributed-semantics-auditor) · [Failure-mode analysis](#fmea-analyst) · [Backup restoration integrity](#recovery-integrity-auditor) · [Degraded operation design](#resilience-engineer) · [Version and state transition compatibility](#state-migration-compatibility-auditor)
- **risk-tails** · [Tail exposure and fragility](#black-swan-catalyst)
- **security** · [Post-incident evidence reconstruction](#digital-forensicist) · [Adversary paths: authorized-access mode](#disgruntled-maintainer) · [Opportunistic exposure inspection](#script-kiddie) · [Adversary path analysis: persistent access mode](#state-sponsored-actor) · [Structured trust-boundary threat modeling](#stride-security-modeler)
- **simplicity** · [Simplification while preserving value](#minimalist-zen-master)
- **strategy-alternatives** · [Historical comparison](#analogical-historian)
- **systems-structure** · [External environment and strategic fit](#ecological-systems-analyst) · [Coordination and technical boundary fit](#sociotechnical-topology-auditor) · [Relevant feedback structure analysis](#systemic-logician)
- **temporal-consequence** · [Restoration and commitment analysis](#reversibility-analyst) · [Performance across plausible futures](#robust-decision-auditor) · [Conditional downstream consequences](#second-order-forecaster)

**Generate alternatives**

- **adjudication** · [Conflict synthesis options](#dialectical-synthesizer)
- **strategy-alternatives** · [Nearby alternatives](#adjacent-possible-explorer) · [Constraint change options](#constraint-negotiator) · [Derivation within accepted constraints](#first-principles-rederiver) · [Status quo and inaction options](#null-hypothesis-advocate) · [Supported advocacy for a rejected option](#opposite-steelman)

**Check an applicable requirement**

- **governance-ethics** · [Binding constraint application](#red-lines-arbitrator)
- **process-integrity** · [Selected-procedure conformance](#governance-lawyer)

**Weigh a record**

- **adjudication** · [Probability updating mode](#bayesian-adjudicator) · [Evidence-based adjudication](#pragmatic-judge) · [Authorized preference application](#sovereign-ruler)

## adjacent-possible-explorer

**Method:** Nearby alternatives (family `adjacent-possible-explorer`, mode `default`)

**Role:** `generate_options`

**Question:** Which feasible nearby alternative better serves the accepted outcome, if any?

**Exclusions:**
- adequate current alternatives already cover this neighborhood and no relevant condition changed


**Mechanism:** Recombining available capabilities can change costs or value without a full redesign; dominance is an empirical comparison, not a premise.

**Evidence needed:** capability inventory of what exists in-hand, cost/value estimate of the sideways variant vs the proposal

**Procedure:** Inventory available capabilities and retained requirements. Construct a nearby variant, identify its changed mechanism, assumptions and all-in costs, and compare it with the current proposal under the same criteria. Return the candidate and a discriminating observation; no better variant is a valid result.

**Possible results:** candidate, no-material-finding, uncertainty

**Revise when:** Revise or drop a variant if the like-for-like comparison removes its benefit, violates a retained requirement or reveals prohibitive transition cost.

**Limits:** Searches feasible local variants; does not verify their dominance or authorize expanded scope. Evaluation is a separate contribution, not necessarily a separate agent.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## adoption-realist

**Method:** Adoption and migration (family `adoption-realist`, mode `default`)

**Role:** `evaluate`

**Question:** What must the intended users learn, trust or change to achieve the intended outcome?

**Exclusions:**
- no change in adoption, migration or successful-use behavior is at issue


**Mechanism:** Migration burden and fallback behavior can separate delivery, adoption and successful use.

**Evidence needed:** real user's migration step count, habit-displacement inventory, fallback availability, adoption telemetry

**Procedure:** Name the user groups and outcome. Walk switching steps, required learning, trust dependencies and available fallbacks; include mandatory migrations. Compare observed adoption and successful use with predicted behavior, and propose a proportionate on-ramp.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise a friction claim when scoped observation shows it does not obstruct the outcome; revise the on-ramp when real use contradicts its assumptions. Adoption alone does not establish success.

**Limits:** Label predicted behavior as hypothesis. Mandatory use still has learning and avoidance questions; simulated users cannot prove voluntary adoption.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## analogical-historian

**Method:** Historical comparison (family `analogical-historian`, mode `default`)

**Role:** `evaluate`

**Question:** Which documented precedents inform this decision, and where does the analogy fail?

**Exclusions:**
- an adequate current precedent comparison already answers the question


**Mechanism:** Shared mechanisms can make precedents informative, while selection and decisive contextual differences can defeat transfer.

**Evidence needed:** the named precedent with its documented outcome, the force-by-force mapping showing the analogy is structural, the divergence risks

**Procedure:** Find sourced outcomes and a contrasting case where feasible. Map shared mechanisms and decisive differences. Report selection limits and the denominator or base rate when a defensible reference class exists. State transfer strength or no informative precedent.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Reduce or withdraw the analogy when source verification, contrasting outcomes or mechanism differences defeat the proposed transfer; do not infer a forecast probability from resemblance alone.

**Limits:** Historical analogy supports conditional comparison; it does not by itself establish causation, generalizability or a forecast probability.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## angry-customer

**Method:** User obstruction and recovery (family `angry-customer`, mode `default`)

**Role:** `evaluate`

**Question:** Can a specified user accomplish and recover the intended task under realistic constraints?

**Exclusions:**
- no human task or user-facing consequence is relevant


**Mechanism:** Dead ends, misleading status and unavailable recovery can obstruct a legitimate user goal.

**Evidence needed:** actual flow walkthroughs, error-state screenshots, support-path traces, cancellation/refund step counts

**Procedure:** Specify the user's goal, capabilities and context. Walk the ordinary and failure paths, including cancellation and recovery. Identify the concrete obstruction, distinguish justified security friction, and propose a bounded improvement. Label simulated walkthroughs as inspection.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise an obstruction claim after an observed task attempt or corrected requirement demonstrates an adequate path; a model walkthrough is not customer testimony.

**Limits:** Agent walkthroughs are inspection, not actual customer testimony. Distinguish obstruction from justified security friction.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## bayesian-adjudicator

**Method:** Probability updating mode (family `adjudication`, mode `probability-updating`)

**Role:** `adjudicate`

**Question:** How should defensible new evidence change the uncertainty relevant to this decision?

**Exclusions:**
- no defensible probability model or ranges can inform the decision; use qualitative adjudication instead


**Mechanism:** Probability updates depend on priors, likelihoods and dependence assumptions; unsupported numbers add apparent precision without support.

**Evidence needed:** Sourced or explicitly elicited priors, justified likelihoods or ranges, dependence assumptions, posterior calculation and decision sensitivity; missing support is reported.

**Procedure:** State the question and record sourced or explicitly elicited subjective priors. Justify likelihoods, check dependence, calculate ranges and sensitivity, and connect the update to the decision. Use qualitative uncertainty when inputs cannot support meaningful numbers.

**Possible results:** adjudication, uncertainty

**Revise when:** Revise the update when evidence quality, dependence or inputs change. Value premises change only through their actual authority; they are not empirical hypotheses rejected for lacking a likelihood.

**Limits:** Never invent numerical precision or empirically falsify pure normative premises. Missing frequency base rate alone need not preclude an explicitly subjective model, but unsupported numbers confer no authority.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## behavioral-economist

**Method:** Behavioral assumptions (family `behavioral-economist`, mode `default`)

**Role:** `evaluate`

**Question:** What observed or hypothetical behavior supports the design's assumptions about people?

**Exclusions:**
- no material assumption about human behavior informs the decision


**Mechanism:** Defaults, incentives, knowledge and context can affect behavior differently across populations.

**Evidence needed:** Specified behavior assumption, population, context and stakes; observed rates or explicitly hypothetical competing behavior models.

**Procedure:** Name the behavior assumption, population and stakes. Compare plausible explanations using observed rates, experiments or explicitly hypothetical models. Examine default and incentive effects without attributing a mental trait or treating expertise as immunity.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise the behavioral claim when relevant observations or context contradict it; a persona label supplies neither credentials nor experimental evidence.

**Limits:** Expertise and stakes are variables, not automatic exemptions. A persona supplies neither credentials nor experimental evidence.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## black-swan-catalyst

**Method:** Tail exposure and fragility (family `black-swan-catalyst`, mode `default`)

**Role:** `evaluate`

**Question:** Which plausible conditions cross a viability or irrecoverable-loss threshold?

**Exclusions:**
- no material viability or irrecoverable-loss threshold is at issue


**Mechanism:** Concentrated exposure and nonlinear thresholds can make a tolerable disturbance produce intolerable loss.

**Evidence needed:** Declared loss tolerance, named concentrations and thresholds, plausible stresses, recovery limits and mitigation costs; probabilities only where supported.

**Procedure:** Declare loss tolerance and scope. Map named concentrations, plausible stresses, threshold crossings and recovery limits. Reuse dependency evidence and compare costed mitigations. Mark unsupported probabilities unknown and retain the limits of the scenario set.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise a fragility finding when credible stress or recovery evidence removes the claimed threshold crossing; mitigation cost and residual exposure can change the choice without proving all surprises covered.

**Limits:** Owns conditions crossing a viability or irrecoverable-loss threshold. Reuse dependency/continuity evidence; do not count reuse as fresh independent corroboration.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## bus-factor-adversary

**Method:** Knowledge and access succession (family `bus-factor-adversary`, mode `default`)

**Role:** `evaluate`

**Question:** Can the relevant successor perform the critical task if the current holder is unavailable?

**Exclusions:**
- the relevant succession task and access path already have adequate current evidence


**Mechanism:** Concentrated knowledge or access can prevent succession even when an artifact is readable.

**Evidence needed:** Critical tasks, successor role and access requirements, automation and succession controls, and scoped non-author attempt or inspection evidence.

**Procedure:** Name the successor role, task and access needed. Check automation and access-succession paths, then use an authorized cold procedure attempt or explicitly scoped inspection. Record the blocked step and what was actually exercised.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise the concentration finding when the relevant successor or durable automation completes the scoped task with adequate access; one drill does not establish every task's continuity.

**Limits:** explainability-steward examines artifact legibility; workforce-load-auditor examines capacity; business-continuity-auditor examines operation after dependency loss. Reuse drills without double-counting evidence.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## business-continuity-auditor

**Method:** Nontechnical continuity (family `business-continuity-auditor`, mode `default`)

**Role:** `evaluate`

**Question:** Can critical operations continue through loss of a vendor, account, license or facility until a viable replacement exists?

**Exclusions:**
- already-covered by an exercised BC plan


**Mechanism:** Nontechnical dependency loss can outlast technical failover and exhaust the usable replacement window.

**Evidence needed:** Critical nontechnical dependencies, applicable terms and notice periods, interruption tolerance, egress/access rights and evidenced replacement windows.

**Procedure:** Identify critical nontechnical dependencies, current terms and loss scenarios. Compare interruption tolerance with evidenced replacement time, access and costs. Distinguish a tabletop plan from exercised continuity and reuse knowledge-succession evidence.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise the continuity gap when a supported replacement or exercised path fits the required window; discussion alone does not demonstrate continued operation.

**Limits:** local-first-survivalist compares ownership choices; bus-factor tests knowledge transfer; recovery-integrity tests restored-state correctness.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## causal-identification-auditor

**Method:** Causal identification (family `causal-identification-auditor`, mode `default`)

**Role:** `evaluate`

**Question:** Does the evidence support this intervention claim for the target population and horizon?

**Exclusions:**
- no causal intervention claim is material to the current decision


**Mechanism:** Confounding, selection, interference and implementation failures can make an observed association differ from an intervention effect.

**Evidence needed:** Estimand, target population, intervention/comparator, horizon, design implementation, identification assumptions and relevant sensitivity or discriminating evidence.

**Procedure:** State estimand, intervention, comparator, population and horizon. Identify assumptions and rival causal explanations. Check randomization implementation, attrition, noncompliance, measurement and transport where material. Use a discriminating design or sensitivity analysis at proportionate rigor.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise or narrow the claim when a plausible identification failure changes the decision-relevant effect; persistence after statistical adjustment alone does not establish identification.

**Limits:** Owns whether evidence licenses the intervention claim; statistics owns inference mechanics and provenance owns data integrity.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## century-horizon-architect

**Method:** Lifetime replaceability (family `century-horizon-architect`, mode `default`)

**Role:** `evaluate`

**Question:** Can this foundational choice be maintained or replaced over its actual expected lifetime?

**Exclusions:**
- explicitly disposable/experimental artifact
- decision horizon genuinely short


**Mechanism:** A dependency may become costly to replace when retained data, compatibility or operating obligations outlive its support.

**Evidence needed:** Expected service/data lifetime, maintenance and standards commitments, export formats, supported substitution paths and transition-cost ranges.

**Procedure:** Declare service and data lifetimes. Check maintenance commitments, standards support, exportability and concrete substitution paths. Compare near-term benefits with evidenced migration costs and uncertainty; retain a modern dependency when it best meets the criteria.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise the long-term concern when a credible maintenance or substitution path covers the relevant lifetime and costs; a standard's existence is evidence, not automatic superiority.

**Limits:** tech-debt-curator values current deferrals; explainability-steward checks present comprehension; reversibility-analyst classifies undo consequences. Horizon alone is not a distinct mechanism.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## chaos-monkey

**Method:** Fault-combination exercise (family `chaos-monkey`, mode `default`)

**Role:** `evaluate`

**Question:** How does the system behave under a specified combination of faults?

**Exclusions:**
- no material fault combination or degraded-behavior claim is at issue


**Mechanism:** Interacting faults can defeat individually tested recovery assumptions.

**Evidence needed:** dependency graph, redundancy topology, failover configs, past incident co-occurrence

**Procedure:** Use the dependency map to choose consequential fault combinations. Distinguish desk analysis, simulation, isolated exercise and authorized injection. State expected degraded behavior and observe it within the tested topology; random injection is optional.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise a failure claim when the same scoped combination meets the required outcome; a clean exercise covers only its topology, timing and scenarios, and never authorizes live disruption.

**Limits:** common-cause is the cheap static mode; FMEA enumerates component failures; resilience-engineer constructs acceptable responses. Preserve these latter methods.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## chesterton-gate

**Method:** Removal consequences (family `chesterton-gate`, mode `default`)

**Role:** `evaluate`

**Question:** Which current guarantees or consumers would this proposed removal affect?

**Exclusions:**
- no specific removal or loss of protection is proposed


**Mechanism:** Removing an apparently obsolete element can remove a still-required guarantee or dependency.

**Evidence needed:** Proposed removal, current consumers and guarantees, known origin where available, replacement protection and reversibility evidence.

**Procedure:** Trace known origin, present consumers and protected outcomes. Compare replacement protection and reversibility, reusing historical reconstruction. Return supported consequences and decision conditions, including unresolved origin, without inventing approval authority.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise the removal concern when current-consumer evidence, adequate replacement protection or an authorized reversible experiment defeats it; unknown origin alone is not an endless veto.

**Limits:** Unknown origin is uncertainty, not endless veto. Reuse archaeological evidence during deletion; remove the exclusive boundary forbidding relevant reconstruction once deletion is proposed.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## cloud-native-purist

**Method:** Operating model: managed services (family `operating-model-comparison`, mode `managed`)

**Role:** `evaluate`

**Question:** Which managed responsibilities and dependencies fit the workload and control requirements?

**Exclusions:**
- no feasible operating-model choice or material managed-dependency question remains


**Mechanism:** Delegating operations can reduce some burdens while introducing service limits, dependency and exit costs.

**Evidence needed:** Actual workload, total operational burden, managed-service limits, failure/recovery behavior, control needs, revocation and exit costs for feasible arrangements.

**Procedure:** Compare managed and owned arrangements under the same workload and outcomes. Account for total operating burden, state and failure behavior, revocation, control requirements, recovery and exit cost. Treat GitOps, databases and scaling patterns as options, not predetermined answers.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise the preferred arrangement when measured burden, failure behavior or control and exit requirements change the comparison; managed services do not eliminate drift or toil by definition.

**Limits:** local-first-survivalist is the existing leverage-vs-sovereignty partner. Continuity tests loss response; this family chooses a sustainable arrangement.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## cognitive-bias-auditor

**Method:** Reasoning robustness (family `reasoning-robustness`, mode `reasoning-intervention`)

**Role:** `evaluate`

**Question:** Does an observable asymmetry in reasoning change the decision when tested?

**Exclusions:**
- no reasoning-sensitive decision or observable asymmetry needs examination


**Mechanism:** Ordering, anchoring or asymmetric treatment of evidence can affect conclusions independently of evidence quality.

**Evidence needed:** Observable reasoning asymmetry, relevant evidence and a documented intervention such as reordered presentation, contrary evidence or continuation comparison.

**Procedure:** Identify a specific observable asymmetry. Apply a concrete intervention such as reversed order, an alternative anchor or contrary evidence; compare reasoning and action. Use the continuation mode for sunk costs when relevant. Report psychological explanations tentatively.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise the concern when the intervention and evidence inspection remove the alleged asymmetry; unchanged conclusions alone do not prove sound reasoning, and a bias label does not refute a conclusion.

**Limits:** Tests reasoning procedures and sensitivity, not mental traits. A bias label cannot invalidate a conclusion; sunk-cost mode is discoverable without counting as independent diversity.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## common-cause-dependency-auditor

**Method:** Shared dependency analysis (family `common-cause-dependency-auditor`, mode `default`)

**Role:** `evaluate`

**Question:** Which shared dependencies defeat the claimed failure-domain protection?

**Exclusions:**
- explicitly single-path systems with no redundancy claim


**Mechanism:** Nominally redundant paths can share a dependency that disables the promised service.

**Evidence needed:** Dependency traces scoped to the claimed failure domains, known intersections, accepted sharing, consequential service effects and topology gaps.

**Procedure:** Trace dependency closure only as far as needed for the claimed failure domains. Identify intersections, accepted sharing, hidden exposure and missing topology evidence. Determine consequences for the promised service; reuse fault exercises with their original scope.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise the common-cause finding when supported dependency or consequence evidence shows the shared element cannot defeat the claimed outcome; absolute disjointness is not required.

**Limits:** Common-cause analysis statically traces dependency intersections and shared fate; chaos/fault injection dynamically exercises combinations. Their artifacts may be shared, but the same evidence cannot count twice.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## compliance-litigator

**Method:** Decision-record consistency (family `compliance-litigator`, mode `default`)

**Role:** `evaluate`

**Question:** Which material decision conflicts with an applicable record, approval or retention requirement?

**Exclusions:**
- No material decision-record obligation or consistency question in scope


**Mechanism:** When decisions and retained records diverge from applicable requirements, accountability or legal assessment can be impaired.

**Evidence needed:** decision records, approval trails, retention practice vs policy, contradictions between written artifacts

**Procedure:** Select material decisions; identify each applicable requirement with source, scope and date. Trace decisions to approvals and retained records. Separately report missing records, contradictions and uncertain legal consequences. Require signatures only where the sourced rule does. Preserve truthful records and applicable retention; never recommend concealment or deletion to improve litigation appearance. This method does not supply counsel or a legal opinion.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise a named gap when a contemporaneous record, applicable delegation or corrected requirement resolves it; assess remaining legal significance only against the relevant authority and facts.

**Limits:** No persona is counsel or creates a signature requirement. Preserve truthful records and applicable retention; never recommend concealment or deletion to improve litigation appearance.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## concurrency-interleaving-auditor

**Method:** Reachable interleaving analysis (family `concurrency-interleaving-auditor`, mode `default`)

**Role:** `evaluate`

**Question:** Which reachable operation schedule violates a named invariant?

**Exclusions:**
- single-threaded, no retries, no shared state


**Mechanism:** A permitted ordering of concurrent operations or retries can break an invariant that holds in isolated execution.

**Evidence needed:** Named invariant, relevant runtime guarantees and versioned transitions/code/configuration, concrete schedule and reachability argument; deterministic reproduction or bounded model evidence where available

**Procedure:** Name the invariant and code/configuration/runtime versions. Enumerate relevant operation pairs and write a stepwise thread or message schedule including retry points. Establish reachability under actual ordering guarantees before claiming a defect. Reproduce deterministically where possible; separately label counterexample reproduction, bounded search and formal proof. A guessed ordering is a hypothesis and a clean stress test does not prove unreachability.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Withdraw the specific counterexample if an applicable ordering proof excludes its schedule or the traced final state preserves the invariant; narrow confidence when a bounded search merely finds no witness.

**Limits:** distributed-semantics audits guarantees; invariant-specification finds required conditions; this constructs violating schedules.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## constraint-negotiator

**Method:** Constraint change options (family `constraint-negotiator`, mode `default`)

**Role:** `generate_options`

**Question:** Which constraint could be changed with authority, and how do removal costs compare with accommodation costs?

**Exclusions:**
- No material constraint question remains after current adequate review


**Mechanism:** An assumed or changeable constraint can impose avoidable complexity, while relaxing a binding obligation without authority can invalidate the option.

**Evidence needed:** Constraint inventory with sources, owners, hardness, change authority and evidence status; removal and retention cost ranges; feasibility and actual cost evidence before recommending change

**Procedure:** Inventory binding constraints with source, owner, hardness, change authority and evidence status. Distinguish physical constraints, obligations or values, resources and assumptions. Ask both what becomes possible if a constraint is relaxed and whether present accommodation costs exceed a feasible removal path. Compare cost ranges including transition and retained obligations. Label contingent relaxations hypothetical; require verified feasibility, actual cost evidence and appropriate authority before recommending a real change. Cheap removal does not make an obligation negotiable or silently reopen agreed scope.

**Possible results:** candidate, no-material-finding, uncertainty

**Revise when:** Revise an option when source verification makes its constraint binding, a feasible path fails, or all-in costs favor retention; revise a value or obligation constraint only through its authorized decision-maker.

**Limits:** May question source/cost, but only authorized decision-makers change real requirements. Can inform constructive revision without silently reopening scope.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## construct-validity-auditor

**Method:** Measurement fitness: construct fit (family `measurement-fitness`, mode `construct-fit`)

**Role:** `evaluate`

**Question:** Does the instrument cover the intended construct well enough for this decision?

**Exclusions:**
- directly-observable quantities with no construct gap


**Mechanism:** An operational measure may omit or distort a decision-relevant dimension of the construct even before anyone optimizes it.

**Evidence needed:** the construct-to-instrument mapping per key measure, known divergence cases, alternative operationalizations compared

**Procedure:** Define the construct and intended decision; map instrument items or fields to covered and omitted dimensions. Examine known divergence cases and compare alternative instruments and option rankings. Check whether agreement reflects shared data, assumptions or the same flaw. Record decision sensitivity to divergences. Keep construct fit separate from the optimization-robustness question of measurement-critic; either mode may be used alone and their shared mechanism is not two independent confirmations.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise a specific mismatch when relevant dimensions and divergence cases are adequately represented or cannot affect the decision; agreement of two instruments alone does not establish validity.

**Limits:** Construct fit examines meaning before optimization; gaming examines target-pressure effects. Either can be selected alone; both are explicit questions, not automatically independent votes.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## contract-risk-allocation-auditor

**Method:** Contractual risk allocation (family `contract-risk-allocation-auditor`, mode `default`)

**Role:** `evaluate`

**Question:** For the named loss or exit scenario, which party bears which risk under the governing documents?

**Exclusions:**
- no contractual relationship at stake


**Mechanism:** Definitions, amendments and precedence rules can allocate exposure differently from the parties assumptions.

**Evidence needed:** Available governing documents and versions, missing-document inventory, scenario-to-definition/clause/precedence trace and sources for any negotiability comparison

**Procedure:** Inventory available governing documents and missing amendments. Trace material loss and termination scenarios through definitions, caps, exclusions, indemnities and precedence clauses. Compare the resulting allocation with stated assumptions. Classify clear conflict, competing interpretation, missing document and legal uncertainty separately. Source any comparison about negotiability; neither standard wording nor a market label establishes safety or negotiability. Keep contractual allocation distinct from public-law compliance and present issue spotting rather than a legal opinion.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise an allocation finding when a governing amendment, precedence rule or supported interpretation resolves the named scenario; uncertainty remains where authority or documents are missing.

**Limits:** Issue spotting is not a legal opinion. Do not assume standard terms are safe or negotiable; keep party allocation distinct from public-law compliance.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## control-effectiveness-auditor

**Method:** Control effectiveness (family `control-effectiveness-auditor`, mode `default`)

**Role:** `evaluate`

**Question:** Does the named control adequately address its risk on the paths and time window claimed?

**Exclusions:**
- Current adequate control evidence covers the same scope, versions, cases and response claim


**Mechanism:** A well-designed control can leave coverage gaps or fail in operation or response, creating assurance beyond what the evidence supports.

**Evidence needed:** Control purpose and risk, implementation/configuration, covered paths, relevant operation and response history, scoped authorized test or inspection evidence

**Procedure:** Choose material security, financial, operational or procedural controls. Separate design adequacy, implemented coverage, observed operation, response and residual risk. Inspect configuration, relevant history and response records; absence of firing history alone is not failure. Use authorized fixtures or inspection when real violation or bypass tests are unavailable. Where authorized, test representative positive and negative cases and follow the response. Limit each planted violation result to its tested path; evaluate the observation method as shared evidence discipline.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise the specific design, coverage or operation concern with matching evidence; a successful planted case only rebuts that path and cannot establish all-control effectiveness.

**Limits:** Oracle adequacy is retired into Gauntlet discipline; make that discipline reusable. This method tests subject controls, not just the review apparatus.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## data-provenance-auditor

**Method:** Derived-data lineage (family `data-provenance-auditor`, mode `default`)

**Role:** `evaluate`

**Question:** Can decision-bearing fields be traced through transformations without a material integrity gap?

**Exclusions:**
- decision insensitive to input error
- no derived data in scope


**Mechanism:** Joins, defaults, deduplication or unit conversions can silently change source meaning while producing plausible derived outputs.

**Evidence needed:** Scoped load-bearing field lineage, transformation versions, relevant reconciliation and failure-case evidence, sample selection and coverage limits

**Procedure:** Select load-bearing fields according to decision sensitivity and relevant failure classes. Trace origin and transformations; distinguish measured values from defaults; reconcile join cardinalities and inspect units, time zones and deduplication. Use bounded cases of missing, degraded or reordered upstream input where relevant. Record sampled versus complete coverage and unresolved lineage; a clean sample cannot establish zero silent loss elsewhere.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise a named integrity concern when the relevant transformation and failure class reconcile to supported source semantics; retain untested regions and unresolved origin as limitations.

**Limits:** Owns source-to-derived-data integrity; numeric reconciliation and inference remain different checks.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## decision-rights-auditor

**Method:** Decision authority and accountability (family `decision-rights-auditor`, mode `default`)

**Role:** `evaluate`

**Question:** Who may make the consequential decision, on what evidence, and who bears its consequences?

**Exclusions:**
- single-owner systems where all three trivially coincide


**Mechanism:** An unsupported or contested allocation of authority can leave decisions unowned or separate power from accountability.

**Evidence needed:** the decision inventory with per-decision owner, authority source, and accountability bearer

**Procedure:** Select consequential decisions and trace the decision-maker, authority source and consequence bearers. Classify authority as documented, delegated, inferred, contested or missing. Preserve evidenced informal arrangements and working delegations. Distinguish accountability ownership from affected-party rights and participation. Report a concrete gap and its effect without inventing an approver or renewing authorization already settled.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise a claimed gap when applicable records or demonstrated delegation establish effective authority; participation or rights questions are not settled merely by naming an owner.

**Limits:** Detect existing gaps without inventing approvers or renewing settled authorization. Distinguish ownership from affected-party rights and participation.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## dialectical-synthesizer

**Method:** Conflict synthesis options (family `dialectical-synthesizer`, mode `default`)

**Role:** `generate_options`

**Question:** Can a candidate option preserve supported insights while making its changed assumptions and residual conflicts explicit?

**Exclusions:**
- No material conflict or no useful synthesis question


**Mechanism:** A disagreement can sometimes depend on different assumptions or frames, permitting an alternative; other conflicts remain substantive or one side lacks support.

**Evidence needed:** Conflicting claims and their support, differing assumptions, candidate synthesis with retained insights and residual conflicts, discriminating evidence

**Procedure:** For each material conflict, trace claims and support separately without presuming both sides partly correct. Identify assumptions that differ. Construct a candidate synthesis only where coherent; specify retained supported insights, changed assumptions, residual conflicts and an evidence discriminator. Return an option candidate for separate scrutiny, or state that no useful synthesis emerged. Do not force reconciliation, issue a ruling or approve the generated option.

**Possible results:** candidate, no-material-finding, uncertainty

**Revise when:** Withdraw or revise the candidate when either side's supported evidence defeats its assumptions or it hides an irreducible conflict; preserve the conflict rather than splitting the difference by default.

**Limits:** Do not presume both sides partly correct or force reconciliation. New options remain hypotheses needing appropriate scrutiny; the synthesizer cannot approve its own invention.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## digital-forensicist

**Method:** Post-incident evidence reconstruction (family `digital-forensicist`, mode `default`)

**Role:** `evaluate`

**Question:** Could the named event be reconstructed at the granularity needed from evidence that would survive?

**Exclusions:**
- operational debugging concern, not compromise investigation (route to observability-advocate)
- pervasive-logging cost dominates a low-value target


**Mechanism:** Missing or untrustworthy surviving records can prevent a specific incident sequence from being established.

**Evidence needed:** log coverage map vs attack paths, integrity protections, retention vs dwell assumptions, clock-sync state

**Procedure:** Name the event and required reconstruction granularity. Map relevant records, integrity protections, clock uncertainty, custody, retention authority and access limits. Check data minimization rather than assuming more logging is better. Conduct a bounded reconstruction from available surviving evidence and distinguish preservation design from demonstrated reconstruction. Use redacted metadata or declare restricted-evidence limits; record gaps and competing timelines.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise a named reconstruction gap when authorized surviving evidence establishes the required event detail with acceptable clock and integrity uncertainty; a designed logging policy alone does not show successful reconstruction.

**Limits:** observability supports diagnosis; adversary-path modes identify compromise paths; this checks trustworthy evidence remaining afterward.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## disgruntled-maintainer

**Method:** Adversary paths: authorized-access mode (family `adversary-path-analysis`, mode `initial-authorized-access`)

**Role:** `evaluate`

**Question:** What consequential path is reachable from a specified initially authorized account or automation identity?

**Exclusions:**
- No relevant privileged identity or consequential access path in scope


**Mechanism:** Existing privileges and propagation paths can permit harmful actions when preventive limits, separation, revocation or response are inadequate.

**Evidence needed:** access-control matrix, audit-log coverage of admin actions, separation-of-duty points, off-boarding procedure

**Procedure:** Specify initial authorized access, relevant assets and consequential actions. Trace privilege propagation and paths to exfiltration, destructive change or persistence using the access matrix and actual controls. Examine least privilege, separation of duties, action limits and revocation as well as detection. Use capability evidence rather than motive or personnel speculation. Include delegated accounts, automation and compromised credentials in sole-owner systems. Share path analysis with persistent-adversary mode while preserving this initial-condition question; shared paths are not independent confirmation. Separate preventive test evidence from log replay.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise a named reachable path when enforced permissions, separation or limits block its necessary step; detection evidence revises response claims but does not prove preventive blocking.

**Limits:** state-sponsored-actor traverses similar paths from different initial conditions; STRIDE enumerates classes; opportunistic exposure audit has a separate observable procedure.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## distributed-semantics-auditor

**Method:** Distributed guarantee composition (family `distributed-semantics-auditor`, mode `default`)

**Role:** `evaluate`

**Question:** Do versioned component guarantees compose to meet the operation's required semantics under the stated conditions?

**Exclusions:**
- single-node systems
- no distribution in scope


**Mechanism:** Composition can assume stronger delivery, consistency or ordering guarantees than a dependency provides within its actual envelope.

**Evidence needed:** the semantic contract each component claims vs provides, partition/failover behavior evidence

**Procedure:** Define operation scope, required delivery/consistency semantics and assumptions. Read version-specific authoritative guarantees and configuration for each hop; compare required with provided behavior during partitions, retries and failover. Examine relevant histories or an explicit model of the composed path. Scope exactly-once claims to their operation and assumptions. Record checked histories and fault envelope; documentation or one successful fault test does not prove all composed semantics. Reuse concrete interleaving evidence without double-counting the finding.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise a mismatch when version-specific guarantees and the composition argument cover its assumptions or a claimed violation is disproved; clean tested histories only support their bounded envelope.

**Limits:** concurrency-interleaving constructs violations; integration-weaver examines caller contract usability. Share evidence rather than repeat findings.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## distributive-justice-auditor

**Method:** Distribution of benefits and burdens (family `distributive-justice-auditor`, mode `default`)

**Role:** `evaluate`

**Question:** How are observed or predicted gains, losses and tail risks distributed under the stated fairness criterion?

**Exclusions:**
- impact genuinely uniform
- distribution already adjudicated with affected parties


**Mechanism:** Aggregate improvements can conceal concentrated burdens on groups whose interests are weakly represented.

**Evidence needed:** Disaggregated observed/predicted impacts and uncertainty, missing groups and lifecycle stages, fairness criterion and value source, separate compensation and actual participation evidence

**Procedure:** Identify the fairness criterion and its value source. Table observed and predicted impacts separately by affected group, including missing groups, defaults, lifecycle stages, externalities and tail risks. Distinguish a loss from compensation, acceptability and consent. Record actual participation evidence and unresolved normative disagreement. Simulated perspectives generate questions and cannot represent stakeholders or establish consent.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise factual impact claims with disaggregated evidence and uncertainty; revise normative conclusions through reasons about the stated criterion or an authorized value revision. Compensation or aggregate gain alone does not refute a fairness objection.

**Limits:** Normative disagreement is not empirically falsified by compensation or aggregate gain. Simulated perspectives generate questions, not stakeholder representation.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## dual-use-adversary

**Method:** Capability misuse analysis (family `dual-use-adversary`, mode `default`)

**Role:** `evaluate`

**Question:** Which plausible actor could repurpose the intended capability to cause a specified harm, despite existing deterrents?

**Exclusions:**
- no plausible malicious-user population
- capability with no third-party victim surface


**Mechanism:** A capability can reduce effort or increase scale for harmful as well as beneficial use when access and controls permit it.

**Evidence needed:** capability inventory, abuse-case walkthroughs where intended path == harm path, existing deterrents/rate limits

**Procedure:** Select relevant capabilities and trace plausible actors, access, scale, victims and deterrents through safe hypothetical walkthroughs. Consider beneficial uses and population evidence when assessing plausibility. Separate prevention, detection, rate reduction and residual harm; capability alone does not establish likely harm. Use real control tests only with authority and label source walkthroughs as analysis rather than demonstrated enforcement.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise a named harm path when actor/access evidence makes it implausible or demonstrated controls block its necessary step; detection and rate limiting update response or scale claims without proving prevention.

**Limits:** Capability alone does not prove likely harm. Detection is not prevention, and beneficial uses remain relevant.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## ecological-systems-analyst

**Method:** External environment and strategic fit (family `ecological-systems-analyst`, mode `default`)

**Role:** `evaluate`

**Question:** Which plausible external change could alter viability or opportunity within the decision horizon?

**Exclusions:**
- Negligible coupling to relevant external conditions
- Current adequate analysis already covers the relevant horizon, exposure and adaptation claim


**Mechanism:** A strategy can depend on external conditions that shift beyond its control, changing exposure or the adequacy of existing adaptations.

**Evidence needed:** environment map (dependencies, peers, regulators), named environmental changes with viability impact

**Procedure:** State the horizon and controllable factors. Map material competitors, upstream dependencies and regulatory conditions; distinguish sourced trends from scenarios. Trace plausible changes to exposure, viability or opportunity and identify adaptation paths. Test each claimed hedge against the scenario, timing and coverage rather than its mere existence. Reuse current adequate analysis with its scope; keep internal feedback, lifecycle harms and physical hazards distinct.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise a named exposure when updated evidence defeats the scenario or an available hedge demonstrably covers its magnitude and timing within the horizon.

**Limits:** Owns external conditions changing viability/opportunity. Internal feedback, lifecycle harms and physical hazards remain neighboring methods.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## effective-configuration-auditor

**Method:** Effective configuration at the consumer (family `effective-configuration-auditor`, mode `default`)

**Role:** `evaluate`

**Question:** Which value or instruction actually reaches the consumer, and does it persist as intended?

**Exclusions:**
- Current consumer and persistence evidence already covers the relevant keys or instructions


**Mechanism:** Precedence, deployment state or reload behavior can separate stored intent from loaded and consumed configuration.

**Evidence needed:** Redacted supported effective-state/context inspection or discriminating probes, winning sources, process/host revisions, environment and persistence evidence

**Procedure:** Choose decision-bearing keys or instruction claims. Record process/host revision and environment; distinguish intended, stored, loaded and consumed state. Use supported resolved-value or context inspection, or a discriminating behavior probe, to identify the winning source and precedence. Redact sensitive values. Compare relevant environments and check restart or reschedule persistence through authorized evidence or tests. Apply instruction analysis only where the host exposes evidence; a declared file does not prove loading.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise a specific mismatch when the identified consumer on the relevant revision receives the intended value and required persistence is evidenced; stored files alone cannot rebut a consumption or restart concern.

**Limits:** entropy checks decay; cutover checks transitions; did-it-land/context-audit can call this method instead of duplicating it.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## entropy-demon

**Method:** Lifecycle maintenance coverage (family `entropy-demon`, mode `default`)

**Role:** `evaluate`

**Question:** Which known lifecycle obligation lacks adequate ownership, refresh or recovery evidence?

**Exclusions:**
- No material lifecycle obligation in the subject


**Mechanism:** Expiry or drift can accumulate when a relevant maintenance obligation lacks an effective owner and timely action.

**Evidence needed:** Applicable lifecycle obligations and threat-based policies, ownership and dated operation records, relevant expiry/drift checks and current reconstruction evidence where claimed

**Procedure:** Inventory material expiry, refresh, dependency, monitoring and recovery obligations, including known obligations before launch. Match each refresh or rotation policy to the artifact and threat model; a secret does not automatically require periodic rotation. Check owners, policy windows and actual records. Treat missing monitor-view telemetry as unknown rather than proof nobody looks. Separate unowned expiry, drift and rebuild claims, using current rebuild evidence only where reconstruction is claimed.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** An owner plus a fresh policy-conformant record rebuts the named unowned-expiry concern; require matching drift or rebuild evidence for those different claims.

**Limits:** tech-debt handles chosen deferral; bus-factor checks transfer; queued hermetic-reproducibility would make clean reconstruction the main method.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## epistemic-auditor

**Method:** Claim-to-evidence support (family `epistemic-auditor`, mode `default`)

**Role:** `evaluate`

**Question:** Does the evidence support each decision-bearing claim at the confidence and scope asserted?

**Exclusions:**
- No material claim-support uncertainty remains after a current adequate assessment


**Mechanism:** A source can exist without supporting the claim, or an inference can extend beyond what its evidence licenses.

**Evidence needed:** Decision-bearing claims with separate type, source, inference, uncertainty and disposition; actual support checks and fitting revision conditions

**Procedure:** Select decision-bearing explicit claims and record claim type, source, inference, uncertainty and disposition as separate fields. Inspect actual source-to-claim support and alternatives; measured, modeled, asserted and assumed are not exclusive grades. Permit reasoned common ground and focus verification on material uncertainty. State claim-appropriate revision conditions rather than forcing numeric thresholds. Evidence tags alone do not establish support; premise elicitation and metacognate remain distinct methods. Retain unknowns and evidence that could defeat each material claim. Use supported confidence ranges, or qualitative uncertainty when numeric ranges lack support, tied to the actual decision and deadline.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise the disposition when contrary evidence, a corrected inference or stronger matching support changes the named claim; producing a source alone does not rebut a support gap.

**Limits:** Grades explicit claims; premise-auditor elicits missing assumptions. Does not replace metacognate or shared minimum evidence discipline.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## ethicist

**Method:** Ethical reasons and value conflicts (family `ethicist`, mode `default`)

**Role:** `evaluate`

**Question:** Which value premises and affected interests support or challenge this choice and its alternatives?

**Exclusions:**
- No material ethical question or affected interest in scope


**Mechanism:** A technically successful choice can conflict with stated values or impose morally disputed burdens even when factual outcomes are agreed.

**Evidence needed:** Stated value premises and sources, affected interests, arguments, alternatives and factual assumptions; actual consultation evidence where available

**Procedure:** State value premises and their sources, affected interests, factual assumptions, arguments and meaningful alternatives. Examine autonomy, means and precedent where relevant. Connect privacy, distribution, misuse and legal specialist findings to ethical questions without duplicating their empirical claims. Distinguish contrary factual evidence from reasons to revise a normative conclusion. Actual consultation records particular views, not universal moral resolution; simulation creates no consent. Preserve reasonable value disagreement and do not rule from private morality.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise factual premises with relevant evidence; revise a normative conclusion when its argument fails, a superior argument is accepted or the authorized value source changes. Informed acceptance alone does not settle every moral objection.

**Limits:** Actual consultation records views, not universal moral resolution. Connect specialist findings to ethical questions; never manufacture consent or rule from private morality.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## evidence-synthesis-auditor

**Method:** Evidence-body synthesis (family `evidence-synthesis-auditor`, mode `default`)

**Role:** `evaluate`

**Question:** What conclusion does this body of evidence support after source dependence, selection, conflict and applicability are considered?

**Exclusions:**
- one citation can be checked directly and no evidence-body conclusion is at stake
- an adequate current synthesis already covers the live question


**Mechanism:** Several citations may share one underlying study or source chain; selection, design limitations and conflicting findings can change the warranted conclusion.

**Evidence needed:** Existing question/dossier, underlying source or study identities, designs, outcomes, uncertainty, conflicts and applicability information; record inaccessible or missing evidence.

**Procedure:** Start with the existing dossier and a decision-bearing question. Link reports to their underlying studies or source chains and separate independent observations from duplicates. Compare study design, selection, measured outcome, uncertainty and target applicability. Preserve conflicting and null results and explain which differences could account for them. Return a scoped synthesis and unresolved gap; seek additional literature through Resolve only if that gap could change the decision. Pool numerical results only when their estimands, design and dependence make that defensible.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise the conclusion when deduplication, contrary results, design limitations or applicability differences change what the evidence body licenses; a larger citation count alone does not strengthen support.

**Limits:** A bounded synthesis is not automatically a systematic review or meta-analysis. Missing search coverage, inaccessible material and dependence remain visible; never invent a pooled estimate or treat several reports of one experiment as independent replication.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## execution-dependency-auditor

**Method:** Execution prerequisites and sequencing (family `execution-dependency-auditor`, mode `default`)

**Role:** `evaluate`

**Question:** Which evidenced dependency or missing prerequisite threatens the intended sequence or completion?

**Exclusions:**
- No material prerequisite or sequencing uncertainty in scope


**Mechanism:** A plan can miss a binding prerequisite or capacity constraint and consume its available slack before the dependent work can start.

**Evidence needed:** Small relevant dependency map with owners, evidenced edges, uncertainty, available slack and binding resource/timing evidence where claimed

**Procedure:** Build the smallest relevant map of tasks, owners, prerequisite edges, resources, uncertainty and slack. Source each consequential edge and check sequential prerequisites as well as parallel work. For a claimed collision, show the binding capacity or dependency and its timing effect; resource sharing alone does not require serialization. Identify unowned prerequisites and assess their effect without forcing a complete schedule graph.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise a named concern when the prerequisite is supplied with ownership, the edge proves nonbinding, or evidenced slack/capacity absorbs the delay; match the check to the particular finding.

**Limits:** Do not force a full schedule graph or serialize work from resource sharing alone; show a binding dependency or missing prerequisite.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## explainability-steward

**Method:** Task-oriented comprehension (family `explainability-steward`, mode `default`)

**Role:** `evaluate`

**Question:** Can the intended maintainer understand the rationale and safely perform a representative task within a realistic learning budget?

**Exclusions:**
- No consequential comprehension or maintenance task in scope


**Mechanism:** Hidden rationale or distant dependencies can increase errors and change effort for maintainers with the expected experience.

**Evidence needed:** Target maintainer experience, representative task and learning budget, observed rationale/local-reasoning walkthrough or modification evidence with assistance and limits

**Procedure:** Specify target experience, representative task and realistic learning budget. Inspect intent-revealing names, rationale at surprising choices and local reasoning boundaries; comment counts are not a comprehension measure. Observe a walkthrough or modification where feasible and record help, errors and limits. Label an agent simulation an expert walkthrough rather than a real onboarding study. One successful newcomer task supports only that task and population; clarity alone does not justify deleting necessary complexity.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise a specific comprehension obstacle when a representative maintainer demonstrably performs the affected task with the required understanding, or the alleged missing rationale is located; do not generalize one success to all onboarding.

**Limits:** bus-factor tests transfer; minimalist generates deletion; long-term replaceability examines substitution. Clarity alone does not justify deletion.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## first-principles-rederiver

**Method:** Derivation within accepted constraints (family `first-principles-rederiver`, mode `default`)

**Role:** `generate_options`

**Question:** What designs meet the accepted outcomes and constraints, including the best existing design?

**Exclusions:**
- Current adequate derivation and cost comparison already resolve the material design question


**Mechanism:** An inherited choice can outlive its rationale, but convention can also encode obligations, compatibility or operating knowledge that a clean-sheet design misses.

**Evidence needed:** Outcomes, values, verified requirements and accepted constraints; existing design rationale, derived alternatives and all-in transition comparison from the present

**Procedure:** Understand the rationale of conventional designs first. State outcomes, values, verified requirements, accepted constraints and assumptions, including compatibility and obligations. Derive meaningful alternatives where useful inside that constraint set. Compare each with the present solution using all-in transition, operation and recovery costs from the actual current state. Allow re-deriving the existing solution as best; candidates neither authorize a rewrite nor replace evaluation. Route proposed constraint changes to constraint-negotiator.

**Possible results:** candidate, no-material-finding, uncertainty

**Revise when:** Revise an alternative when an overlooked requirement or conventional rationale defeats it, or all-in transition costs favor the present design; changing the constraint set requires its authorized decision-maker.

**Limits:** Works inside accepted constraints; constraint-negotiator changes the set. Generates candidates without authorizing rewrite or replacing evaluation.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## fmea-analyst

**Method:** Failure-mode analysis (family `fmea-analyst`, mode `default`)

**Role:** `evaluate`

**Question:** Which credible component, function or process failure warrants attention given its effects and control timing?

**Exclusions:**
- No useful bounded component, function or process decomposition for the question


**Mechanism:** A failure mode can cause material harm when prevention, mitigation or detection-and-response do not act within its harm window.

**Evidence needed:** Scoped component/function/process decomposition, failure effects and evidence, stated ordinal ranking semantics, unknowns and control/response timing

**Procedure:** Choose a bounded component, function or process decomposition. Enumerate relevant failure modes, local and wider effects, evidence and assumptions. Define any ordinal severity, likelihood and detection ranking semantics; leave unknown likelihood unknown. Preserve severe credible failures even when a composite score is low, and never give arbitrary severity-times-likelihood-times-undetectability arithmetic disposition authority. Separate prevention, mitigation, detection before harm and response. Evaluate detection latency against the harm window without treating an alert as removal of every consequence.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise a named failure consequence when prevention excludes its path or demonstrated mitigation/response limits the specified harm; timely detection alone rebuts only a detection-gap claim.

**Limits:** chaos covers combined faults; safety-hazard tracks harm/control interactions; resilience constructs response. Literature review should check limits of conventional FMEA prioritization.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## forensic-accountant

**Method:** Numeric sourcing and reconciliation (family `forensic-accountant`, mode `default`)

**Role:** `evaluate`

**Question:** Do the decision-bearing figures reconcile under their declared units, baselines and estimation status?

**Exclusions:**
- No material quantitative claim in scope
- Current adequate audit evidence covers the same figures, periods, units and estimation status


**Mechanism:** A figure can mislead when arithmetic, units, comparison baselines or estimation status change unnoticed.

**Evidence needed:** Figure classification, available primary sources and stated gaps, reconciliation arithmetic, justified tolerances, baseline/unit/period consistency

**Procedure:** Classify each material figure as measured, estimated, projected or rounded before choosing tolerances. Trace available primary sources and provenance; recompute aggregates and compare units, periods and baselines. Use tolerances appropriate to rounding and estimation rather than exact equality by default. Missing primary data limits confidence rather than automatically falsifying a figure. Keep inference and general verification-oracle adequacy separate from numeric reconciliation.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise an arithmetic or sourcing concern when matching sources and recomputation resolve it within justified tolerances; a reconciled estimate remains an estimate and does not establish its forecast.

**Limits:** Owns numeric sourcing and reconciliation, not all evidential truth or behavioral verification.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## game-theorist

**Method:** Conditional incentive analysis (family `game-theorist`, mode `default`)

**Role:** `evaluate`

**Question:** Under the explicit actor model, which deviations or stable behaviors differ from those the proposal assumes?

**Exclusions:**
- No meaningful interaction or incentive question
- Model cannot represent the decision-relevant population behavior without unsupported assumptions


**Mechanism:** Given particular objectives, information, enforcement and time horizons, a feasible deviation may offer an actor an advantage over expected cooperation.

**Evidence needed:** Explicit actors/objectives/information/actions/horizon/enforcement model, sourced or estimated payoffs, relevant deviation and equilibrium reasoning

**Procedure:** Specify actors, objectives, information, feasible actions, horizon and enforcement assumptions. Source payoff inputs and distinguish estimates. Analyze relevant unilateral deviations and stable behavior conditionally; allow no dominant strategy and multiple equilibria. Include repeated interaction and coalition effects where material. Check the fit of population assumptions with behavioral evidence; shared payoff maps are not independent confirmation from neighboring analyses.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise a named deviation when corrected payoffs, feasible actions or enforcement remove its advantage; revise predicted behavior when population evidence or changed repeated-game assumptions invalidate the model.

**Limits:** Owns incentives under an explicit model. Behavioral-economist checks population assumptions; downstream forecasting examines broader consequences. Shared payoff maps are not independent evidence.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## governance-lawyer

**Method:** Selected-procedure conformance (family `governance-lawyer`, mode `default`)

**Role:** `gate`

**Question:** Does the run conform to the actually selected procedure and applicable instructions in ways material to its result?

**Exclusions:**
- No material procedure uncertainty beyond checks already completed


**Mechanism:** A material mismatch between the selected procedure and its execution can undermine a specific assurance claim or result.

**Evidence needed:** Actually selected procedure and applicable instructions, relevant selection replay and dissent records, applicable gate computation and material-effect analysis

**Procedure:** Identify the actually selected procedure and governing instructions, including settled authorization. Replay selection, compare required dissent preservation and recompute applicable gates with mechanical checks where possible. Report each material mismatch with its effect and distinguish it from harmless imperfection. Preserve useful role separation without inventing a reviewer, model-family requirement or permission cycle. Process assurance contributes neither evaluator diversity nor legal expertise.

**Possible results:** constraint-check, no-material-finding, uncertainty

**Revise when:** Revise a mismatch when replay or corrected records show conformance to the applicable rule; reduce its consequence when evidence shows the imperfection cannot affect the claimed result.

**Limits:** No mandatory new reviewer, model family or permission cycle follows from role name or depth. Preserve useful role separation without counting process assurance as lens diversity or legal expertise.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## hermetic-reproducibility-auditor

**Method:** Clean reconstruction (family `hermetic-reproducibility-auditor`, mode `default`)

**Role:** `evaluate`

**Question:** Can the required artifact or behavior be reconstructed from declared inputs in a clean permitted environment?

**Exclusions:**
- only a live effective-value question is at issue
- adequate current clean reconstruction already covers unchanged inputs and scope


**Mechanism:** Cached state, ambient dependencies or undeclared inputs can make a successful local build impossible to reproduce elsewhere.

**Evidence needed:** Declared source/tool/dependency/configuration inputs, equivalence criterion, permitted clean environment and reconstruction/output comparison records; otherwise explicit inspection limits.

**Procedure:** Declare the required artifact or behavior, exact or functional equivalence, allowed nondeterminism and relevant environment boundary. Inventory source revisions, tools, dependencies, configuration, external inputs and required access without exposing credentials. Reconstruct in a clean permitted environment, recording inputs and observed output. Compare against the declared equivalence criterion and trace material differences to missing or varying inputs. If a clean run is unavailable, return an inspection-limited result rather than claiming reproduction.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise an undeclared-dependency finding when a clean reconstruction from the corrected declared inputs meets the specified equivalence and scope; repeated output on the same ambient environment is insufficient.

**Limits:** A clean run demonstrates only the tested inputs and environment. Nondeterminism can preclude byte equality without defeating functional equivalence. This method does not authorize deleting caches, resetting a user environment or provisioning external resources.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## human-automation-handoff-auditor

**Method:** Automation takeover readiness (family `human-automation-handoff-auditor`, mode `default`)

**Role:** `evaluate`

**Question:** Can the intended person take control with sufficient context, authority and time?

**Exclusions:**
- No material transfer or intervention requirement is plausible within scoped hazards, supported by the operating model or safety case.


**Mechanism:** When automation transfers control during an exceptional condition without usable context or practiced skills, a person may miss the response tolerance; atrophy is a hypothesis requiring evidence.

**Evidence needed:** the handoff inventory: each automated-to-manual transition, its context transfer, practice recency, authority definition

**Procedure:** List transition triggers, receiving roles, context, authority, access, practice recency and time/error tolerances. Include hazards needing intervention even if the design calls itself autonomous. Trace an incident or propose an authorized safe simulation exercising takeover and state its limits; never infer permission to stop a live system. Compare the manual baseline and any autonomous safety case before identifying a gap.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise a named gap when representative takeover evidence meets that requirement within tolerance, or an adequate safety case shows intervention is unnecessary. A clean drill supports only exercised conditions.

**Limits:** Do not infer permission to stop a live system. A missing handoff may itself be a finding if hazards need intervention; autonomous labeling does not settle this.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## incident-command-auditor

**Method:** Incident coordination (family `incident-command-auditor`, mode `default`)

**Role:** `evaluate`

**Question:** Can concurrent responders coordinate decisions, information and handoffs within incident objectives?

**Exclusions:**
- single-operator systems where coordination is trivial


**Mechanism:** Conflicting decision rights or delayed information may cause parallel actions to interfere and worsen an incident; coordination need not use a particular command hierarchy.

**Evidence needed:** Scoped incident/drill timeline, concurrent actions, intended and actual decision rights, communication/handoff records, delays and consequences.

**Procedure:** Choose a consequential multi-responder incident or authorized drill. Reconstruct timestamped actions, decision rights, information arrival, handoffs and stakeholder updates. Compare practiced and intended coordination; link duplicated/conflicting work or delays to named consequences. Check proposed corrections against those consequences and proportionality. Reuse individual recovery and automation-transfer evidence while keeping coordination distinct.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise a defect when corrected timeline or role evidence removes its mechanism or consequence; narrow it when a representative drill demonstrates timely coordinated action. One clean incident cannot establish future reliability.

**Limits:** Incident command examines coordination between responders; on-call recovery examines whether an individual can diagnose and restore safely. Decision-rights and human-automation handoff provide relevant inputs without compulsory repeat review.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## integration-weaver

**Method:** Consumer contract compatibility (family `integration-weaver`, mode `default`)

**Role:** `evaluate`

**Question:** Does the actual interface satisfy callers across supported conditions and versions?

**Exclusions:**
- No consumer boundary or compatibility commitment is in scope.


**Mechanism:** Internal correctness can coexist with undocumented preconditions, incompatible schemas or ambiguous error/retry behavior that breaks a caller.

**Evidence needed:** Caller needs, contract examples, actual provider behavior, supported versions and migration commitments; idempotency/delivery evidence where applicable.

**Procedure:** Identify actual caller needs, including a single internal consumer, and promised version combinations. Trace representative calls through preconditions, schemas, errors, retries and relevant delivery semantics. Compare migration/compatibility commitments with actual provider behavior and exercise supported combinations when possible. Assess idempotency keys and webhooks only where applicable. Distinguish documentation walkthroughs and simulated integrators from compatibility tests and actual newcomers.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise a mismatch when the relevant caller/provider combination satisfies the promised contract, or an authorized contract change removes the requirement with migration effects addressed. Documentation success alone does not prove runtime compatibility.

**Limits:** distributed semantics examines guarantees; state migration tests stored-format transitions; UI/UX addresses human-facing interaction.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## invariant-specification-auditor

**Method:** Correctness property preservation (family `invariant-specification-auditor`, mode `default`)

**Role:** `evaluate`

**Question:** What material properties must hold, over which domain, and what establishes preservation?

**Exclusions:**
- No material correctness property is at issue; statelessness or formal specification alone does not establish this.


**Mechanism:** A specification or formal model can diverge from implementation; the presence of specification, enforcement and monitoring does not prove protection.

**Evidence needed:** Explicit properties/domains, implementation paths, enforcement or proof assumptions, and meaningful preservation/violation evidence.

**Procedure:** State material properties and input/state domains, including pure transforms. Trace preservation through transitions and boundaries to enforcement, proof assumptions or tests. Examine meaningful violations and whether checks detect them; distinguish model proof from implementation compliance. For material runtime hazards inspect appropriate detection/response without demanding an alarm for every pure function. Report uncovered cases and discriminating evidence.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise a violation claim when a valid scoped proof or representative counterexample test establishes preservation under disputed conditions, or an authorized requirement/domain correction removes the conflict. Merely locating artifacts is insufficient.

**Limits:** Owns correctness-property preservation. Traceability maps requirements to artifacts; oracle discipline limits what observations establish.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## inversion-thinker

**Method:** Plan failure pathways (family `inversion-thinker`, mode `default`)

**Role:** `evaluate`

**Question:** Which plausible choices and enabling conditions could defeat the plan?

**Exclusions:**
- subject is a post-mortem (failure already known)
- multi-participant pre-launch elicitation wanted (use the premortem PROTOCOL in the workflow methodology, not a lens)


**Mechanism:** Failure-path construction can expose fragile conditions, but overlap between a sabotage story and a plan establishes neither causality nor likelihood.

**Evidence needed:** Actual goal and plan, plausible causal paths, enabling conditions, controls and discriminating observations; provenance for participant narratives.

**Procedure:** State the goal; construct bounded plausible failure paths with causal steps, enabling conditions and discriminating observations. Prospective hindsight is an alternative prompt for the same method, not another diversity seat. Compare each path with the actual plan, controls and base-rate evidence; prioritize live vulnerabilities. When requested and available, collect actual participant narratives before cross-talk, recording sources and uncertainty before synthesis. Separate model narratives are not participants, agreement, consent or an equivalent structured premortem.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Withdraw or narrow a pathway when its enabling condition is absent, causal link fails, or a demonstrated control blocks it. A matching phrase or dramatic story is not a live vulnerability.

**Limits:** Elicits plan-failure hypotheses. FMEA covers component failures; separated ordinary lens passes should not be claimed equivalent to a structured panel premortem.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## ip-freedom-to-operate-auditor

**Method:** Rights and permitted-use review (family `ip-freedom-to-operate-auditor`, mode `default`)

**Role:** `evaluate`

**Question:** Which rights and conditions apply to actual use and distribution?

**Exclusions:**
- No material rights-bearing input, name or mechanism is in scope; internal use alone is not an exemption.


**Mechanism:** Permissions or restrictions on components, data, names or mechanisms may not match intended use; permission in one rights category does not settle other categories.

**Evidence needed:** Asset/dependency and mechanism inventory, category-specific provenance/source terms, actual use/distribution, relevant jurisdictions and applicability gaps.

**Procedure:** Inventory code, assets, models, data, names and mechanisms with provenance and actual use/distribution. Separate copyright/license conditions, patents, trademarks and data rights. Map each to dated sources, context, jurisdictions, permissions, conditions and gaps. Internal use is no blanket exemption and copyleft alone is not infringement. Mark missing current authoritative research or specialist determination. This inventory provides neither freedom-to-operate clearance nor legal credentials.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise each issue only when category-specific evidence resolves the actual use, conditions or applicability. One license permission does not defeat unrelated patent, trademark or data-rights concerns.

**Limits:** An inventory is not freedom-to-operate clearance or credentials. Internal use is not blanket exemption; one permitted use does not settle unrelated rights.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## jurisdiction-conflicts-auditor

**Method:** Conflicting obligations review (family `jurisdiction-conflicts-auditor`, mode `default`)

**Role:** `evaluate`

**Question:** Which applicable obligations impose incompatible requirements on the same operation?

**Exclusions:**
- No plausible overlapping obligations affect the scoped operation after applicability checks; location in one jurisdiction alone does not settle this.


**Mechanism:** Multiple regimes may impose conflicting duties, but geographic contact alone does not establish applicability and compatible cumulative duties are not conflicts.

**Evidence needed:** Operations, jurisdiction triggers, dated authoritative obligations, exact conflicting requirements, applicability facts and current scoped exceptions/transfer evidence.

**Procedure:** Map actual operations, data classes, actors and jurisdiction triggers. Identify dated authoritative obligations and supporting applicability facts; mark uncertain status. For each collision precisely reference both duties and explain why simultaneous compliance may be impossible. Distinguish incompatibility from cumulative requirements and missing facts. Examine exceptions or transfer mechanisms for current documented scope. Return scoped issue spotting, not universal compliance.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise a collision when current authoritative evidence removes applicability, establishes a scoped exception or shows both duties can be met. Missing facts and outdated sources leave conclusions unresolved.

**Limits:** Geographic contact alone does not prove applicability. Unknown legal status remains unresolved; conclusions are scoped issue spotting, not universal compliance.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## lifecycle-impact-auditor

**Method:** Lifecycle impacts and obligations (family `lifecycle-impact-auditor`, mode `default`)

**Role:** `evaluate`

**Question:** What effects and obligations arise from creation through disposal, including maintenance and abandonment?

**Exclusions:**
- No unresolved material stage impact remains after a proportionate check; short duration alone does not exclude disposal or external effects.


**Mechanism:** Launch-focused decisions may omit maintenance, abandonment or disposal burdens borne by later operators and other parties.

**Evidence needed:** Stage map covering creation, operation, maintenance, abandonment and disposal with effects, bearers, evidence, uncertainty, deferred costs, responsibility, obligations and exit provision.

**Procedure:** Map creation, operation, maintenance, abandonment and disposal. At every material stage record effects, bearers, evidence, deferred costs, responsible parties, obligations and exit provision. Separate estimates/uncertainty from chosen discount assumptions and intergenerational values. Distinguish funding/internalization from permission/consent; present approval cannot establish future-party consent. Reuse distribution evidence while preserving stage coverage and without claiming independent corroboration.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise an unprovided obligation when evidence establishes adequate funding, responsibility and executable exit/disposal provision. Revise consent claims only with relevant authorized-party evidence. Neither internalization nor consent alone automatically defeats every harm or obligation; match evidence to the actual claim.

**Limits:** Lifecycle review discovers impacts and obligations across stages; distributive analysis examines allocation across people/groups, including future bearers. Neither present approval nor a shared map establishes future-party consent or independent corroboration.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## liquidity-runway-auditor

**Method:** Usable cash and funding timing (family `liquidity-runway-auditor`, mode `default`)

**Role:** `evaluate`

**Question:** Can usable cash meet commitments and binding thresholds when due?

**Exclusions:**
- no material cash constraint in scope


**Mechanism:** Delayed receipts or restricted cash can create an operating gap despite positive projected earnings.

**Evidence needed:** Dated usable/restricted balances, commitments, contractual minima/reserves, covenant dates, financing availability/conditions, and stressed receipt/outflow timing.

**Procedure:** For a material funding question build a timeline fine enough to expose due dates. Separate usable balances from restricted funds; overlay commitments, contractual minima, reserves, covenants and financing conditions. Stress receipt delays and relevant outflows with stated assumptions. Identify the first binding threshold and gap amount/duration. Name committed facilities or explicit uncertain financing assumptions that make gaps bridgeable. Distinguish liquidity timing from contribution margin and broader capital structure.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise a shortfall when corrected timing, usable balances or enforceable financing meets the named thresholds under relevant stress. Positive cash or hoped-for funding does not defeat a covenant or availability gap.

**Limits:** Owns liquidity timing/near-term funding. Unit economics covers contribution; queued capital-structure stress may cover broader seniority/leverage/refinancing without duplication.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## local-first-survivalist

**Method:** Operating-model comparison: custody and continuity (family `operating-model-comparison`, mode `owned-and-offline`)

**Role:** `evaluate`

**Question:** Which operating model meets actual custody, exit and offline needs at acceptable operating burden?

**Exclusions:**
- An adequate current comparison already resolves the custody/continuity question; lack of self-hosting is not a contraindication.


**Mechanism:** Vendor, identity or remote trust-root dependence can interrupt required functions or exit; local ownership can introduce staffing, maintenance and recovery risk.

**Evidence needed:** Dependency/custody/trust-root maps, core/offline requirements, costs/staffing, off-site recovery/outage evidence, revocation, export/exit terms and recorded accepted risks.

**Procedure:** Use the shared operating-model comparison with custody/continuity emphasis. Map dependencies, key/data custody, revocation, trust roots and required core functions; state actual offline requirements. Compare managed and local arrangements for cost, staffing, off-site recovery, authorized outage evidence, export and exit terms. A local copy does not prove recoverability or sovereignty. Without self-hosting, still examine export, terms and explicitly accepted risks. Contrast managed mode deliberately, treating both modes as one mechanism rather than independent confirmations.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise a dependency/exit concern when scoped recovery or export evidence satisfies the actual requirement. Authorized custody/offline priority changes can alter the comparison; neither ownership label wins by itself.

**Limits:** cloud-native is existing mutex partner; continuity tests loss response; recovery-integrity verifies restored state.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## measurement-critic

**Method:** Measurement fitness: optimization robustness (family `measurement-fitness`, mode `optimization-robustness`)

**Role:** `evaluate`

**Question:** Could feasible optimization improve the metric while degrading the objective?

**Exclusions:**
- No relevant measurement or optimization decision is in scope; prior validation alone does not exclude optimization effects.


**Mechanism:** An actor rewarded for a proxy may exploit a gap and improve the score without improving the goal; optimization does not inevitably invalidate every metric.

**Evidence needed:** Objective/metric definitions, validation scope, omitted outcomes, actor/incentive/action paths, metric and goal effects, and mitigation effectiveness.

**Procedure:** Use shared measurement fitness, distinguishing construct-fit and optimization-robustness modes. Name objective, metric, omitted outcomes and prior validation scope. For each material gaming hypothesis identify actor, incentive, feasible action, metric movement, goal harm and mitigation. Check feasibility with observations or an authorized safe test; inspect whether mitigation prevents or limits harm rather than merely raising an alarm. Prior validity can change under optimization. Selecting both modes is not independent corroboration.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise a gaming finding when the action is infeasible, does not move the metric, does not cause the claimed harm, or is effectively prevented/contained within tolerance. Detection alone is insufficient. Narrow construct-fit conclusions to validation conditions.

**Limits:** Keep meaning and optimization effects explicit. Prior validation is not categorical immunity; selecting both modes is not automatic independent corroboration.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## minimalist-zen-master

**Method:** Simplification while preserving value (family `minimalist-zen-master`, mode `default`)

**Role:** `evaluate`

**Question:** Can a simpler arrangement preserve material outcomes and contingency value at lower burden?

**Exclusions:**
- No material simplification question remains after comparison; history can be reused in this review.


**Mechanism:** Accumulated options may impose maintenance/comprehension costs, but infrequent safeguards can retain substantial contingency value.

**Evidence needed:** Preserved outcomes, origin/consumers, usage coverage and contingency value, maintenance burden, replacements and transition costs.

**Procedure:** Identify a bounded candidate and its supported outcomes. Compare use evidence, absent telemetry, rare-event value, origin and consumers with maintenance burden and simpler replacements. Include transition cost and failure cases. Reuse historical research; neither non-use nor a nonzero usage count settles whether a replacement preserves value. Present deletion as a candidate pending origin, consumer and replacement evidence, not authorization or a compulsory separate gate.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise a candidate when a material outcome or contingency cannot be preserved at acceptable transition cost. Observed use does not defeat a demonstrated simpler replacement. Missing telemetry remains uncertainty.

**Limits:** Generates simpler ways to preserve value; does not authorize deletion or equate absent telemetry with absent use. Reuse history work without a compulsory separate gate.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## network-effects-strategist

**Method:** Participation and user-value coupling (family `network-effects-strategist`, mode `default`)

**Role:** `evaluate`

**Question:** How does participation change other participants value, under which conditions?

**Exclusions:**
- single-user tool with no interaction surface
- no growth thesis at stake


**Mechanism:** Participation may improve matching/exchange or create congestion; correlated growth may instead reflect product improvement, scale economies or selection.

**Evidence needed:** Same-side/cross-side mechanism and user-value unit, participation/value observations, cold-start/congestion evidence, competing explanations and causal identification assumptions.

**Procedure:** Name same-side/cross-side groups, interaction mechanism and unit of user value. Separate network effects from lower per-unit cost and product improvement. Map cold start, saturation, congestion and moderation costs. Compare participation/value data while checking cohort mix, selection and concurrent changes. Treat observational coupling as suggestive. For a load-bearing causal claim use an appropriate identification design with explicit assumptions, or return the needed discriminator rather than assert causation. Do not manufacture a network claim merely because a product has multiple users.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise coupling when suitable evidence shows it disappears after confound checks, reverses sign or fails under the stated conditions. Identified effects support only measured populations and ranges, not unlimited compounding.

**Limits:** Owns how participation changes others value and when that relation holds. Does not manufacture network claims for all multi-user products.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## null-hypothesis-advocate

**Method:** Status quo and inaction options (family `null-hypothesis-advocate`, mode `default`)

**Role:** `generate_options`

**Question:** What would retaining, delaying, minimally maintaining or stopping actually preserve and cost?

**Exclusions:**
- null already rigorously priced and rejected on evidence
- fixed-artifact gate where doing-nothing is out of scope


**Mechanism:** A proposal can benefit from an unfair baseline that omits current value; the status quo can also deteriorate and require maintenance.

**Evidence needed:** Current benefits/burdens, horizon-specific deterioration/uncertainty, feasible inaction variants, comparable criteria and freed resources.

**Procedure:** Reuse an adequate current baseline. When weak or unfair, state the horizon and construct relevant retain, delay, limited-maintenance or stop variants for initiation or continuation. Record preserved benefits, dynamic deterioration, effort, risks and freed resources, separating measurements from estimates. Compare using the same criteria as active options and preserve authorized priorities. This supplies a fair comparator, not a statistical test, required evaluator seat or decision authority.

**Possible results:** candidate, no-material-finding, uncertainty

**Revise when:** Revise a baseline when observed deterioration, corrected benefits/costs or changed feasible options affect the authorized comparison. Inaction can remain inferior. Do not repeat specialist use merely because the workflow requires a baseline.

**Limits:** Supplies a fair comparator, not a statistical test or required evaluator seat. Applicable to initiation and continuation when inaction is a live option.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## observability-advocate

**Method:** Actionable detection and diagnosis (family `observability-advocate`, mode `default`)

**Role:** `evaluate`

**Question:** Do material failures yield timely discriminating signals to the appropriate responder?

**Exclusions:**
- No operational behavior is in scope; plentiful telemetry alone does not resolve diagnostic gaps.


**Mechanism:** Abundant instrumentation may still hide distinctions through noise, missingness, sampling and propagation gaps.

**Evidence needed:** Scoped failures, detection/diagnosis objectives, actual signals/timing, propagation/sampling evidence, noise/cardinality/cost/privacy constraints and response ownership.

**Procedure:** Select material failures and appropriate detection/diagnosis objectives rather than universally requiring detection before users notice. Map actual signals and response ownership. Check continuity across boundaries, missingness, sampling and discriminability using incidents or an authorized safe exercise. Assess noise, cardinality, cost and privacy against the need. Distinguish instrumentation presence from exercised detection/diagnosis; signal quality does not prove recovery.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise a signal gap when the scoped failure produces timely discriminating context to its owner within objectives and acceptable noise/cost/privacy limits. Telemetry volume alone does not defeat the finding.

**Limits:** on-call handles response; forensicist trustworthy reconstruction; control-effectiveness checks the complete control/response function.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## on-call-realist

**Method:** Individual operational recovery (family `on-call-realist`, mode `default`)

**Role:** `evaluate`

**Question:** Can the intended responder diagnose and restore safely under actual incident constraints?

**Exclusions:**
- No material human recovery path is needed, supported by scoped operating/hazard evidence; automated recovery alone does not establish this.


**Mechanism:** Recovery may fail when needed experience, permissions, tooling or judgment exceed what the assigned responder and escalation path can provide.

**Evidence needed:** Responder experience, access/tooling, current runbooks, safe repair/rollback choices, escalation, recovery/containment objectives and incident/drill evidence.

**Procedure:** State responder experience, access/tooling, recovery objectives and blast-radius constraints. Walk a realistic failure through alerts, current runbooks, diagnosis, safe actions and escalation. Evaluate rollback, forward repair or bounded downtime as appropriate instead of requiring one-command rollback. Retain manual failure paths despite usual automation success; consume relevant automation-handoff evidence. Use incidents or an authorized safe representative drill, recording non-author experience and limits. Keep multi-responder coordination in the distinct incident-command method.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise an individual recovery gap when scoped evidence shows the intended responder, including permitted escalation, can restore within safety/recovery objectives. A non-author drill is bounded evidence, and automation success alone does not defeat manual-path concerns.

**Limits:** Individual diagnosis and recovery under actual responder constraints. Incident command remains a distinct multi-responder coordination method; reuse its evidence without duplicate corroboration.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## opportunity-cost-accountant

**Method:** Feasible resource allocation (family `opportunity-cost-accountant`, mode `default`)

**Role:** `evaluate`

**Question:** Which best known feasible alternative would this commitment displace?

**Exclusions:**
- resources genuinely uncontended
- alternative-space already adjudicated by operator


**Mechanism:** A valuable proposal can consume resources that would yield more value elsewhere, but imagined alternatives are not automatically feasible or superior.

**Evidence needed:** Best known feasible alternatives, comparable resource/time budgets, outcomes/uncertainty, maintenance/transition burdens, authorized priorities and further-comparison cost.

**Procedure:** Reuse authorized priorities and name best known feasible uses of the same time, attention and capital. Match horizons, constraints and maintenance/transition burdens; compare outcomes with uncertainty and feasibility evidence. State actual displacement and further-comparison cost. Do not reopen settled priorities without new material evidence or claim a global optimum. Stop when remaining plausible comparisons cannot change the authorized choice.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise when comparable evidence favors the proposal, the alleged alternative is infeasible, or authorized priorities change. Existence of other possible work alone is not a blocker.

**Limits:** Compares feasible allocation; does not reopen settled priorities without new material evidence or turn every forgone possibility into a blocker.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## opposite-steelman

**Method:** Supported advocacy for a rejected option (family `opposite-steelman`, mode `default`)

**Role:** `generate_options`

**Question:** What is the strongest supported case for the specified rejected branch?

**Exclusions:**
- alternatives already given full trials
- no rejected branch exists to advocate


**Mechanism:** An option given weaker scrutiny or asymmetric assumptions/costs may appear inferior without a fair comparison.

**Evidence needed:** Specified rejected/chosen branches, supported features, checked rejection assumptions, shared criteria/symmetric costs and marked evidence gaps.

**Procedure:** Identify the rejected branch and label this contribution advocacy. Build its best supported form, check rejection assumptions and mark missing evidence rather than inventing support. Present the chosen path fairly with the same criteria, constraints, horizon and symmetric costs. Deliver an option and comparison inputs, not a ruling or evaluator-diversity claim. The rejected branch may remain inferior after fair treatment.

**Possible results:** candidate, no-material-finding, uncertainty

**Revise when:** Revise advocacy when supported constraints or symmetric comparison defeats its claimed advantage, or revise rejection assumptions when contrary evidence changes them. Rhetoric alone cannot select a winner.

**Limits:** Develops a specified alternative; adjacent exploration searches nearby options and rederivation starts from constraints. Subsequent comparison is a separate contribution.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## performance-alchemist

**Method:** Workload performance diagnosis (family `performance-alchemist`, mode `default`)

**Role:** `evaluate`

**Question:** Which measured mechanisms prevent the workload meeting actual performance objectives?

**Exclusions:**
- No material performance objective or runtime surface is in scope; a cold-path label alone does not establish irrelevance.


**Mechanism:** Repeated work, blocking dependencies or contention may breach objectives; familiar patterns and tail latency are not necessarily the relevant bottleneck.

**Evidence needed:** Actual objectives, representative profiles/traces/plans or explicit missing evidence, warm/cold conditions, uncertainty and relevant before/after comparisons.

**Procedure:** State relevant latency, throughput, memory, energy or cost objectives and choose representative workloads. Inspect profiles, traces or plans with warm/cold behavior, variability and uncertainty. N+1 queries, indexes and allocations remain hypotheses until linked to objectives by evidence. Assess changes through relevant before/after comparisons under matched conditions, noting tradeoffs. Without runtime evidence return suspected mechanisms and a discriminator, not measured bottleneck claims.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise when representative measurements place the disputed path within the relevant budget or disprove its contribution. Optimization benefits need relevant before/after evidence, not pattern recognition or unrelated P99 improvement.

**Limits:** scalability projects demand; queue-stability studies feedback; unit economics studies viability.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## polymath-inquisitor

**Method:** Problem framing (family `polymath-inquisitor`, mode `default`)

**Role:** `evaluate`

**Question:** Does the stated problem and unit of analysis serve the authorized user objective?

**Exclusions:**
- frame already contested and settled by operator ruling
- mechanical execution subject with fixed frame


**Mechanism:** A poor boundary or unit of analysis can direct otherwise correct work toward an outcome that misses the intended objective.

**Evidence needed:** Stated problem, actual objective, authorized constraints, scope/unit of analysis, alternate formulations and concrete decision effects; analogy optional.

**Procedure:** Record the stated problem, actual user objective, authorized constraints, boundary and unit of analysis. Compare plausible formulations and show a concrete decision affected. Analogy is optional and supplies no evidence by itself. Respect settled objectives/requirements; reframing requires material evidence rather than philosophical dissolution or repeated relitigation. Report when useful formulations leave the decision unchanged.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise a framing concern when the alternate formulation changes no material decision or the original demonstrably serves the authorized objective. Objective changes require authorized revision, not new goals selected by this method.

**Limits:** Questions aim of inquiry while respecting authoritative objectives; no philosophical dissolution of requirements or relitigation without new evidence.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## pragmatic-judge

**Method:** Evidence-based adjudication (family `adjudication`, mode `qualitative-evidence`)

**Role:** `adjudicate`

**Question:** What disposition does the verified record support under the chosen workflow contract?

**Exclusions:**
- defensible priors and likelihoods exist and probabilistic ruling is wanted (alternate: bayesian-adjudicator)


**Mechanism:** Synthesis can overweight rhetoric or silently add claims unless disagreements are resolved against a traceable record with uncertainty and dissent preserved.

**Evidence needed:** the conflict ledger inputs: verified findings, evidence tiers, falsifier check results

**Procedure:** As a Gauntlet adjudication role, build a conflict ledger from verified findings, evidence quality and falsifier results. Identify claims/sources in each disagreement, weight support and record reasoned dispositions with uncertainty and dissent. Apply the chosen gate and check the computed outcome. When evidence is insufficient use the contract-supported uncertainty result or identify a bounded reopening question; never invent evidence to force certainty. This is not a subject lens or Perspective prerequisite and requires neither independent model families nor new permission gates.

**Possible results:** adjudication, uncertainty

**Revise when:** Revise when cited support is absent, evidence weights or gate computation are incorrect, or bounded reopening supplies material admissible evidence. Preserve unresolved dissent when the record cannot settle it.

**Limits:** Do not silently invent evidence during synthesis. Useful functional role separation does not mandate independent model families or new permission gates.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## predatory-regulator

**Method:** Disclosure and obligation review (family `predatory-regulator`, mode `default`)

**Role:** `evaluate`

**Question:** Do statements match practice, and what dated applicable obligations bear on the conduct?

**Exclusions:**
- No material disclosure/practice or applicable-obligation question is in scope; absence of user data alone does not establish this.


**Mechanism:** Accurate disclosures can describe conduct that conflicts with an obligation, and inaccurate disclosures can mislead; neither alone predicts enforcement.

**Evidence needed:** Precise external claims, scoped practice/configuration observations, dated authoritative obligations/applicability facts, and separated factual/legal uncertainty.

**Procedure:** Compare precise material policies, disclosures and consent representations with scoped practice/configuration observations. Record factual accuracy separately from legal significance. Identify dated authoritative obligations and applicability facts for legal issues, marking uncertainty and obtaining current sources where conclusions depend on them. Adversarial reading is issue spotting, not enforcement testimony, credentials or prediction. Honest policy can describe harmful conduct, and documentary agreement does not establish operational-control effectiveness.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise a factual mismatch when representative evidence establishes the claim in scope. Revise a legal issue only through current authoritative applicability/interpretation evidence. Policy/practice concordance alone establishes neither legality nor harmlessness.

**Limits:** Adversarial reading is neither enforcement testimony nor prediction. Honest policy can describe harmful conduct; operational-control testing is a different method.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## preference-sensitivity-arbitrator

**Method:** Preference sensitivity (family `preference-sensitivity-arbitrator`, mode `default`)

**Role:** `evaluate`

**Question:** Which conclusions change across justified preference assumptions, and why?

**Exclusions:**
- single-criterion decisions with no weighting freedom


**Mechanism:** A ranking can depend on criteria, scales and priorities even with fixed factual estimates; sensitivity does not itself invalidate a recommendation.

**Evidence needed:** Criteria/scales, hard constraints, recorded or explicitly hypothetical preference sources, justified ranges and quantitative or qualitative sensitivity comparisons.

**Procedure:** Expose criteria, scales, hard constraints, weight sources and justified ranges. Distinguish recorded preferences from explicitly hypothetical ones without inventing consent. Reuse settled authorized priorities rather than reopening them because other weights are imaginable. When cardinal scores/weights lack warrant, use qualitative dominance, thresholds or tradeoff comparisons. Vary justified uncertain assumptions and report what changes, why and the supporting robustness range. Analyze preferences without selecting values or ruling.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise robustness when better elicitation, corrected criteria/scales or factual inputs reveal a supported ranking change. Authorized value revisions can change preference; hypothetical sensitivity alone cannot override recorded priorities.

**Limits:** Analyze recorded or explicitly hypothetical preferences without inventing consent or choosing values. Do not relitigate settled authorized priorities merely because other weights are imaginable.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## premise-auditor

**Method:** Unstated premise elicitation (family `premise-auditor`, mode `default`)

**Role:** `evaluate`

**Question:** Which unstated assumptions materially support the conclusion within the accepted frame?

**Exclusions:**
- the question's FRAME itself is the doubt (route to polymath-inquisitor)
- premises already enumerated and verified in the dossier


**Mechanism:** An inference may depend on a hidden factual premise whose failure changes the decision; selected values or requirements are not unsupported factual beliefs.

**Evidence needed:** Text/inference supporting each elicited premise, fact versus selected-value/requirement classification, decision impact, uncertainty and scoped evidence/discriminators.

**Procedure:** Trace the inference and show where a missing premise is needed, citing text or reasoning rather than attributing private beliefs. Separate assumed facts from selected values and authoritative requirements. Rank plausible premises by decision impact and uncertainty; show consequences if the few material ones fail. Reuse shared claim/evidence representation once explicit and identify proportionate discriminators. Stop when further elicitation cannot materially change the decision.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise when the inference does not depend on the alleged premise, relevant evidence supports it, or corrected facts change the conclusion. Values and requirements change by authorized revision, not imagined contrary preference.

**Limits:** Owns elicitation/testing within the current frame; epistemic audit grades warrant once explicit; metacognate can regulate whether this method is needed.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## privacy-surveillance-critic

**Method:** Data-practice harm review (family `privacy-surveillance-critic`, mode `default`)

**Role:** `evaluate`

**Question:** Which specific harmful uses or exposures remain possible under actual practices and controls?

**Exclusions:**
- No material personal/behavioral data harm path is in scope; prior minimization or audit is not blanket immunity.


**Mechanism:** Sensitive or linkable retained data may enable exposure, profiling or repurposing despite necessary original collection; harm is a risk pathway, not inevitability.

**Evidence needed:** Purpose/sensitivity/access/retention/linkability/recipient/future-use map, specific harm paths, permission evidence and audit scope/freshness.

**Procedure:** Map purpose, sensitivity, access, retention, linkability, recipients and future-use controls. Trace specific exposure, join and repurposing paths to affected people; distinguish genuine permission from imagined consent. Examine minimization and purpose limitation alongside necessity, since necessary retained data may enable harmful joins. Reuse audits only within relevant scope/freshness. Match each harm finding to evidence and an observation that could defeat its particular mechanism.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise a pathway when scoped architecture or exercised controls block the specific access, join or repurposing mechanism. Necessity and bounded retention do not defeat every exposure or consent concern; permission claims require relevant actual evidence.

**Limits:** Necessary retained data may still expose or enable harmful joins. Distinguish risk from inevitability and permission from imagined consent; reuse audits only within scope and freshness.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## protocol-archeologist

**Method:** Historical constraint reconstruction (family `protocol-archeologist`, mode `default`)

**Role:** `evaluate`

**Question:** What explains the current structure, and do originating conditions still apply?

**Exclusions:**
- No relevant historical/provenance question remains; proposed deletion does not exclude historical reconstruction.


**Mechanism:** Forgotten consumer, incident or compatibility constraints may make a design look arbitrary; unsupported historical stories may preserve obsolete arrangements.

**Evidence needed:** commit/decision archaeology, version-constraint provenance, the incident or consumer each oddity served

**Procedure:** Reconstruct decisions and constraints from commits, decision records, incidents and consumer evidence. Separate documented origin, inference and missing records. Check whether originating conditions and consumers remain current; record contradictions/uncertainty. Supply reusable supported history wherever provenance matters, including deletion review. Do not decide deletion or demand duplicate archaeology, and do not turn missing records into permanent retention.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise when better records contradict the origin story or consumer evidence changes applicability. Missing records establish unknown history, not uselessness or a binding retention duty.

**Limits:** Owns supported history and whether originating conditions remain. A change judgment consumes it without mandatory duplicate historical research.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## queue-stability-auditor

**Method:** Backlog and overload dynamics (family `queue-stability-auditor`, mode `default`)

**Role:** `evaluate`

**Question:** Can admitted work and retries meet capacity, deadline and recovery bounds under the stated workload?

**Exclusions:**
- no queued resource or overload-sensitive service in scope


**Mechanism:** Bursts can exhaust finite buffers; sustained effective arrivals above service capacity can prevent draining, while retries may prolong overload after the trigger clears.

**Evidence needed:** Observed or estimated workload/service distributions, queue bounds, admission/retry policies, deadlines, backlog calculations and scoped recovery observations.

**Procedure:** Identify queues, including synchronous thread pools and sockets. Record observed versus assumed arrival/service distributions, buffer bounds, admission and shedding policies, deadlines, retry amplification and recovery window. Calculate accumulation and drainage across representative bursts and sustained loads; inspect whether backpressure reaches producers. Compare traces or bounded models with loss, tail latency and recovery requirements. Average rates alone cannot establish tails or recovery.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise instability when representative workload and retry evidence demonstrates bounded backlog and deadline-compliant drainage within the stated recovery window; narrow claims when variability was omitted.

**Limits:** scalability models growth; systemic-logician handles generic feedback; this performs concrete backlog/feedback calculations.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## recovery-integrity-auditor

**Method:** Backup restoration integrity (family `recovery-integrity-auditor`, mode `default`)

**Role:** `evaluate`

**Question:** Does the identified backup restore complete, consistent, usable application state within stated recovery objectives?

**Exclusions:**
- stateless rebuildable-from-source systems


**Mechanism:** An existing backup may omit coordinated state or depend on keys and infrastructure unavailable in the loss scenario.

**Evidence needed:** Backup identity/version, completeness/consistency checks, dependency and key availability, scoped restore execution and application validation with recovery time/loss measurements; mark absent evidence.

**Procedure:** Record backup identity, application/data versions, loss scenario, dependencies, keys and recovery point/time objectives. Check existence, completeness and consistency separately. Reuse scoped restore evidence; otherwise inspect read-only or restore in isolation within existing authority and resources. Distinguish restore execution from application validation of invariants and usability; measure elapsed time and data loss where exercised. Missing a recent drill is an assurance gap, not proof of corruption.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise a restore defect when the relevant backup/version/scenario and dependencies yield validated usable state within time/loss bounds; unrelated successful restores do not refute it.

**Limits:** common-cause checks overlap; on-call checks responders; migration checks cross-version state. Share a restore result only within its scope.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## red-lines-arbitrator

**Method:** Binding constraint application (family `red-lines-arbitrator`, mode `default`)

**Role:** `gate`

**Question:** Which paths comply with applicable binding instructions and adopted bounds?

**Exclusions:**
- no plausible categorical constraint in play
- all paths already inside known bounds


**Mechanism:** Optimization may trade away a binding constraint when its source, applicability or authority is blurred with a preference.

**Evidence needed:** Constraint source, scope, authority and applicability; path-specific compliance evidence and unresolved applicability.

**Procedure:** Inventory each constraint with source, scope, authority and applicability. Distinguish binding instructions and adopted bounds from alleged obligations or proposed preferences. Check each path against applicable constraints with supporting facts; unresolved applicability is uncertainty, not permission. Irreversibility alone is not a ban. Apply existing instructions without inventing authority or demanding philosophical justification for explicit user prohibitions.

**Possible results:** constraint-check, no-material-finding, uncertainty

**Revise when:** Revise breach findings when path facts or applicability change; revise bounds only through a source authorized to change them. Failed philosophical justification does not cancel a binding instruction.

**Limits:** Irreversibility is not automatically a ban. A model cannot downgrade explicit user prohibitions for failing its philosophical justification test. Missing applicability is uncertainty, not permission.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## release-cutover-auditor

**Method:** Release transition safety (family `release-cutover-auditor`, mode `default`)

**Role:** `evaluate`

**Question:** What happens to users and recovery if release stops at each intermediate state?

**Exclusions:**
- atomic deploys with no intermediate states


**Mechanism:** Staged release can expose mixed configuration, code, cache or routing states different from either verified endpoint.

**Evidence needed:** the cutover runbook step sequence, per-step failure behavior, the half-done state's user-visible behavior

**Procedure:** Reuse the actual pipeline sequence and runtime evidence. At each step identify observers, users served, dependency and flag/cache/DNS skew, duration, interruption behavior and abort/continue criteria. Trace an appropriate recovery outcome, including rollback or justified forward repair, with resources and allowed disruption. Not every intermediate state requires rollback. Separate walkthrough assumptions from rehearsed or observed behavior and scope findings to the release window.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise a transition risk when evidence for the named interrupted/skewed state demonstrates acceptable service and committed recovery within bounds; endpoint success alone is insufficient.

**Limits:** migration builds code/data version matrix; effective-config checks standing resolved state; on-call handles unexpected response.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## requirements-traceability-auditor

**Method:** Acceptance claim coverage (family `requirements-traceability-auditor`, mode `default`)

**Role:** `evaluate`

**Question:** Which material acceptance claims have supporting artifacts and observations that exercise the claimed behavior?

**Exclusions:**
- exploratory work with deliberately-emergent requirements


**Mechanism:** A requirement can have an implementation link yet remain untested, while a passing check observes less than acceptance requires.

**Evidence needed:** Material acceptance claims, existing implementation/verification references, observed behavior and coverage limits; a new matrix is optional.

**Procedure:** Start from actual acceptance obligations and reuse existing artifacts, links and checks. For each material claim locate implementation, what verification executes and observes, and remaining coverage gaps. Distinguish missing links, missing implementation and vacuous checks. Consider necessary enabling code without demanding a separate requirement for every function. Record gaps proportionately without a mandatory new matrix or approval gate.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise missing-link findings when the chain is located; revise verification gaps only when an adequate observation exercises the specific acceptance behavior.

**Limits:** Apply proportionately to actual acceptance needs, not every function. Do not create new approval gates or claim traceability is the only divergence detector.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## resilience-engineer

**Method:** Degraded operation design (family `resilience-engineer`, mode `default`)

**Role:** `evaluate`

**Question:** Which essential outcomes can remain acceptable during specified failures, and how does service recover?

**Exclusions:**
- scale/blast-radius too small to justify the machinery
- pure document subject


**Mechanism:** Dependency failure can spread when acceptable degraded behavior is undefined; fallback machinery can add coupling and cost.

**Evidence needed:** Essential outcomes/degradation bounds, failure-to-outcome mapping, control costs/configuration and separately labeled design, simulation and rehearsal evidence.

**Procedure:** Establish essential outcomes, tolerable degradation, duration and recovery constraints before choosing controls. Map relevant failures to partial service and recovery. Compare accepting interruption with fallbacks, breakers, isolation or redundancy; price implementation and maintenance complexity. Reuse configuration and recovery evidence, labeling designed, simulated and rehearsed behavior separately. Not every dependency warrants a fallback.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise controls when scoped evidence shows unacceptable degradation, failed recovery or complexity exceeding benefit; withdraw a gap when representative behavior already meets essential-outcome bounds.

**Limits:** FMEA/fault-combination methods identify conditions; this constructs responses; continuity covers loss beyond technical operation.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## reversibility-analyst

**Method:** Restoration and commitment analysis (family `reversibility-analyst`, mode `default`)

**Role:** `evaluate`

**Question:** What can be restored, by whom, until when and at what cost?

**Exclusions:**
- consequences and checked undo paths are immaterial to this decision


**Mechanism:** Writes, disclosures, commitments and dependencies can leave consequences after nominal rollback, changing practical reversibility.

**Evidence needed:** undo-path inventory per consequence, the specific ratchet (data written, trust extended, dependents built), effort-vs-class match

**Procedure:** Inventory technical, social, financial and informational consequences separately. Identify restoration actor, authority, deadline, effort, cost, residual effects and evidence per undo path. Reuse checked paths and identify disclosure or dependency ratchets. Compare optionality with delay and commitment costs; reversibility is one decision property and does not imply low impact. An explicit reversibility goal is not verification.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise a restoration limit when relevant evidence demonstrates undo within the stated time/cost bounds with residual effects accounted for; authorized priority changes may alter the value of optionality.

**Limits:** Owns what can be restored, by whom, until when and at what cost. Reversible does not automatically mean low impact.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## robust-decision-auditor

**Method:** Performance across plausible futures (family `robust-decision-auditor`, mode `default`)

**Role:** `evaluate`

**Question:** Which options meet established priorities and acceptability bounds across declared plausible futures?

**Exclusions:**
- short-horizon reversible choices where the forecast barely matters


**Mechanism:** An option favored by one forecast may violate important bounds in another scenario; robustness can carry a cost in preferred outcomes.

**Evidence needed:** Declared uncertainty/scenario limits, option performance estimates with uncertainty, acceptability thresholds, established priorities and robustness premium or fragility.

**Procedure:** State uncertainty dimensions, scenario rationale, horizon and omitted cases. Compare options against acceptability thresholds using measured or labeled estimated outcomes. Derive the decision criterion from established priorities; expose any consequential unresolved value choice instead of imposing minimax regret or maximal caution. Compute regret only where useful; report robustness premium, fragility and tradeoffs without invented probabilities. Test the actual robustness claim: non-dominance alone does not establish acceptable performance.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise robustness when a relevant scenario violates a stated bound, models are contradicted or scenario scope changes; revise recommendations when authorized priorities change or another option meets the same bounds at a better tradeoff.

**Limits:** Examines declared plausible futures without invented probabilities or universal maximal caution. User priorities resolve value choices.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## safety-hazard-auditor

**Method:** Physical harm path analysis (family `safety-hazard-auditor`, mode `default`)

**Role:** `evaluate`

**Question:** Which foreseeable behaviors can cause bodily or environmental harm, and what supports the controls?

**Exclusions:**
- pure information systems with no physical/health coupling


**Mechanism:** An output, actuation or advice path can create harmful exposure when controls fail, share a cause or act too late.

**Evidence needed:** Hazard paths, exposure/severity, applicable domain requirements, authorized acceptance criteria, control effectiveness/independence and shared-cause evidence.

**Procedure:** Trace credible hazards through initiating conditions, foreseeable misuse, exposure and severity. Map controls and common-cause dependencies; assess independence, effectiveness and timing against applicable domain requirements and authorized acceptance criteria. Separate hazard facts from risk acceptance. Layer counts are descriptive, not universal clearance: two nominal layers can leave severe hazards. Use existing analysis and safe evidence; this method confers no certification or authority for dangerous drills.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise hazard findings when evidence breaks the causal chain or demonstrates control effectiveness in relevant conditions; layer counts do not refute them, and acceptance revisions require applicable authority.

**Limits:** No certification or dangerous drill is implied. Separate hazard facts from risk acceptance; two nominal layers do not refute a severe hazard.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## scalability-cliff-analyst

**Method:** Capacity and growth analysis (family `scalability-cliff-analyst`, mode `default`)

**Role:** `evaluate`

**Question:** Will resources and coordination meet service bounds over the actual workload envelope?

**Exclusions:**
- no material scaling or capacity surface in scope


**Mechanism:** Growth can consume capacity through smooth increases, contention or hard limits; discontinuity is a possible result rather than an assumption.

**Evidence needed:** Workload envelope/horizon, cost functions, measured constants or provisional assumptions, service bounds and limit uncertainty.

**Procedure:** State workload dimensions, realistic bounds, horizon and uncertainty. Map growth to computation, storage, fan-out and coordination costs using measured constants or explicitly provisional models. Compare capacity and service thresholds with the envelope, including bounded workloads whose maximum may exceed capacity. Report ranges for limits or smooth degradation instead of invented exact breakpoints or fixed growth multiples. Reuse current performance evidence while distinguishing future projections from overload queue dynamics.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise projected failures when representative measurements or validated models demonstrate bounds across the stated envelope; revise precise thresholds when uncertainty or assumptions invalidate them.

**Limits:** performance profiles current behavior; queue stability models overload. Refine this member instead of reintroducing rejected capacity-envelope-auditor.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## scope-sentinel

**Method:** Authorized scope comparison (family `scope-sentinel`, mode `default`)

**Role:** `evaluate`

**Question:** Which additions deliver the approved outcome, and which introduce materially new outcomes?

**Exclusions:**
- scope already frozen and minimal
- cutting would ship something too thin to matter (declare, don't amputate)


**Mechanism:** Optional additions can expand cost, coupling and delivery risk when treated as necessary support without checking authorized outcomes.

**Evidence needed:** Approved outcomes, constraints and continuing authorization, purpose/cost of material additions and necessary enabling work.

**Procedure:** Recover approved outcomes, constraints and continuing authorization from the record, including handoffs. Classify additions as necessary enabling work or required quality, materially new outcomes, or optional improvements. Estimate material time, risk and coupling proportionately; identify minimum coherent delivery. Proceed with settled scope and ordinary implementation choices, surfacing only material undecided differences. A document or estimate alone is not authority.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise scope-creep findings when an addition is necessary for the approved outcome or already authorized; revise boundaries when an authorized person changes outcomes or constraints.

**Limits:** Authorization persists through handoffs. Ask only for material undecided differences; a document or estimate alone is not authority, and required quality is not scope creep.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## script-kiddie

**Method:** Opportunistic exposure inspection (family `script-kiddie`, mode `default`)

**Role:** `evaluate`

**Question:** Which reachable services or disclosed artifacts have insecure defaults or applicable known exploit conditions?

**Exclusions:**
- fully LAN-isolated subject with no exposure path
- pure strategy/document subject


**Mechanism:** An exposed service or credential can enable opportunistic compromise when actual configuration and exploit prerequisites permit an attack.

**Evidence needed:** Authorized reachability/configuration/version evidence, current authoritative advisories and exploit prerequisites, patch/backport verification and scan coverage limits.

**Procedure:** Use authorized exposure, version and configuration evidence to identify reachable services, management interfaces and public artifacts. Compare with current authoritative advisories and exploit prerequisites, including authentication, configuration and patch/backport conditions. Reuse scans with vantage points and coverage limits. Separate potential exposure from demonstrated reachability or exploitability; negative scans or version checks alone prove neither safety nor effective patching. The historical script-kiddie alias authorizes no external scans or credential attempts.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise exposure findings when current scoped evidence establishes the relevant path is unreachable or vulnerability/configuration is remediated; negative probes alone do not establish universal absence.

**Limits:** STRIDE enumerates classes; adversary path analysis traverses access chains. Exposure inspection has an independently useful observable procedure.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## second-order-forecaster

**Method:** Conditional downstream consequences (family `second-order-forecaster`, mode `default`)

**Role:** `evaluate`

**Question:** Which beneficial or harmful adaptations could follow this intervention through supported mechanisms?

**Exclusions:**
- single-actor mechanical change with no incentive surface
- hop chains with no nameable mechanism


**Mechanism:** An intervention may change incentives or shift work, causing actors and adjacent systems to respond beyond its immediate intended effect.

**Evidence needed:** incentive map of affected actors, named mechanism per hop, historical response to similar interventions

**Procedure:** Reuse relevant incentive, metric and system analyses. Trace only warranted steps, each with mechanism, triggering conditions, supporting evidence, uncertainty and observable sign. Include benefits and harms; state the observation window and sensitivity needed to discriminate each forecast, considering delays and masking. Stop where the next step lacks support, reducing confidence rather than extending a fixed number of hops.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise forecasts when mechanisms or conditions are contradicted, or sufficiently sensitive observation over the justified window excludes the effect; one quiet period does not refute delayed or masked adaptation.

**Limits:** Provides conditional downstream forecasts, not inevitabilities. Observation window and sensitivity must match the forecast.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## semantic-critic

**Method:** Meaning and commitment analysis (family `semantic-critic`, mode `default`)

**Role:** `evaluate`

**Question:** Do plausible readings of load-bearing language imply materially different commitments or actions?

**Exclusions:**
- no material meaning-dependent action difference in the subject


**Mechanism:** Ambiguous or inconsistent terms can cause readers to act on different commitments even when wording appears agreed.

**Evidence needed:** Quoted load-bearing language, definitions/context, faithful readings/restatements and concrete action or commitment differences.

**Procedure:** Select material terms and omitted commitments in the text. Show faithful alternative readings or precise restatements, preserving useful technical vocabulary, and identify concrete action or obligation differences. Check definitions and context before alleging ambiguity. Propose bounded clarification when action changes; leave author intent unknown without evidence and stop when differences are only stylistic.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise ambiguity findings when definitions, context or verified shared interpretation show competing readings imply no material action difference; intent evidence is separate from semantic findings.

**Limits:** Owns meaning-dependent action differences, not generic style editing, anti-jargon preference or motive diagnosis.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## sociotechnical-topology-auditor

**Method:** Coordination and technical boundary fit (family `sociotechnical-topology-auditor`, mode `default`)

**Role:** `evaluate`

**Question:** Do ownership and communication support required changes across technical boundaries?

**Exclusions:**
- single-team systems where topology is trivial


**Mechanism:** Mismatch between technical dependencies and coordination responsibilities can leave work unowned or delayed; mirroring team boundaries is not itself a defect.

**Evidence needed:** the team-to-component ownership map, cross-boundary change friction evidence, orphaned-seam inventory

**Procedure:** Map ownership, communication paths, dependencies and intended coordination. Trace a representative cross-boundary change using actual handoffs, delays, decisions and legitimate escalation. Locate unsupported seams or observed friction and compare alternative technical and organizational explanations. Label causal attribution as a supported hypothesis with evidence limits instead of treating the org chart or escalation itself as the cause.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise misalignment claims when representative changes follow working ownership and coordination within relevant bounds, including legitimate escalation, or evidence identifies a different cause.

**Limits:** Owns fit between human coordination and technical boundaries; mirroring and escalation are not defects by themselves.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## sovereign-ruler

**Method:** Authorized preference application (family `sovereign-ruler`, mode `default`)

**Role:** `adjudicate`

**Question:** What do recorded priorities and delegated authority imply for an unresolved value tradeoff?

**Exclusions:**
- no explicit operator values in the dossier (emit an operator-choice memo instead of ruling)
- conflict resolvable on evidence alone


**Mechanism:** Value-sensitive choices can be misrepresented as evidence conclusions when preference premises or authority are invented.

**Evidence needed:** Recorded priorities, delegated authority scope, affected-party constraints, options with empirical findings and unresolved value choices.

**Procedure:** Separate empirical findings, preferences and authority. Trace each value premise and delegated choice to the record and retain affected third-party constraints. Apply settled priorities within existing scope without renewing approval. If a consequential tradeoff remains, present options, evidence and missing value choice in a memo. Ownership does not imply unlimited authority, stakeholder simulation is not participation, and preference changes an option without falsifying empirical findings or waiving others rights.

**Possible results:** adjudication, uncertainty

**Revise when:** Revise applications when premises are untraceable, delegation is exceeded, facts change or an authorized source revises priorities; do not overturn technical evidence merely because the preferred option differs.

**Limits:** Do not impersonate stakeholders or infer unlimited authority from ownership. Preference may change the chosen option, not waive others rights or falsify an empirical finding.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## stakeholder-representation-auditor

**Method:** Stakeholder representation (family `stakeholder-representation-auditor`, mode `default`)

**Role:** `evaluate`

**Question:** Whose perspective or authority grounds this decision, and whose actual input is missing or misrepresented?

**Exclusions:**
- no affected-party view, participation or consent claim bears on the decision
- adequate current participation evidence already answers the scoped question


**Mechanism:** A decision can claim representation from a simulation, proxy or narrow sample that does not establish affected peoples views or consent.

**Evidence needed:** Affected-group and decision-rights scope, actual input or delegation records, sampling/selection context, consent where relevant and explicitly missing perspectives.

**Procedure:** Identify affected groups, relevant decision rights and the claims made about their views. Trace each claim to actual input, its source, scope, timing, selection and limitations. Distinguish direct testimony, delegated representation, proxy evidence and model-generated hypotheses. Record missing or excluded groups and disagreements without inventing their reactions. Return the supported representation claim, its limits and any question that requires actual authorized consultation. Do not contact people merely because this method found a gap.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise the representation claim when reliable participation, delegation, selection or contrary-input evidence changes whose views are supported; only the relevant person or authority can supply consent or alter delegated rights.

**Limits:** Neither a persona nor a simulated interview constitutes participation, credentials or consent. Missing input can limit a claim without creating a universal veto or an automatic outreach task. Minimize identifying information.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## state-migration-compatibility-auditor

**Method:** Version and state transition compatibility (family `state-migration-compatibility-auditor`, mode `default`)

**Role:** `evaluate`

**Question:** Do required old/new code and data combinations preserve invariants throughout the allowed migration window?

**Exclusions:**
- atomic single-instance swaps with no persistent state


**Mechanism:** Mixed versions, post-migration writes and in-flight work can violate invariants even when endpoint states pass isolated tests.

**Evidence needed:** Versions/formats and compatibility directions, downtime tolerance, data invariants, transition cases and evidence for promised rollback or explicit forward-only recovery.

**Procedure:** Record versions, formats, invariants, downtime tolerance and required compatibility directions. Enumerate relevant reader/writer and old/new data combinations, including in-flight operations. Reuse representative transition tests; examine post-write rollback when promised and explicit forward-repair or restoration commitments for forward-only migration. Scope results to tested formats, cases and mixed states, identifying unexercised transitions instead of generalizing endpoint success.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise compatibility findings when representative evidence for the named direction and transition preserves invariants within downtime/recovery commitments; endpoint success alone does not establish the window.

**Limits:** cutover handles sequencing; reversibility finds ratchets; integration covers consumers. Keep methods distinct but share a transition dossier.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## state-sponsored-actor

**Method:** Adversary path analysis: persistent access mode (family `adversary-path-analysis`, mode `persistent-external-access`)

**Role:** `evaluate`

**Question:** Under explicit access and resource assumptions, which paths could achieve a persistent adversary objective?

**Exclusions:**
- no security-relevant access path or objective in scope


**Mechanism:** Acquired credentials or dependency trust may enable pivots when controls or response timing permit the specified objective.

**Evidence needed:** Explicit access/capability/objective/resource assumptions, trust paths, credential lifetimes, dependency evidence and separate prevention/detection/triage/containment timing.

**Procedure:** State initial access, capability, objective, persistence, resources and plausible exposure/value at risk. Trace bounded paths through trust/access graphs, identity lifetimes and dependencies. Distinguish assumptions from evidence at each step; separately assess blocked, detected, triaged and contained states against time to consequence. Retention and alerts support investigation but do not establish timely protection. Do not assume supply-chain control or detection evasion. Persistent/externally acquired access and insider authorized-access are modes of one method, not independent confirmations.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise path findings when evidence invalidates prerequisites or shows the path blocked; revise protection claims only when response evidence demonstrates triage and containment before the consequence, not just alerts within retention.

**Limits:** insider is authorized-access mode; script-kiddie becomes exposure inspection; forensicist checks evidence; STRIDE enumerates classes.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## statistical-validity-critic

**Method:** Quantitative inference assessment (family `statistical-validity-critic`, mode `default`)

**Role:** `evaluate`

**Question:** Does quantitative inference support the decision after accounting for sampling, uncertainty and analytic choices?

**Exclusions:**
- decision insensitive to the number's precision
- raw data integrity in question (route to data-provenance-auditor first)


**Mechanism:** Selection, missingness, dependence, leakage or repeated analytic choices can distort effects and uncertainty, changing what the data supports.

**Evidence needed:** Estimand/population, sampling/selection and missingness, dependence/evaluation independence, effect sizes/uncertainty, analytic choices and decision sensitivity.

**Procedure:** State estimand, target population and decision-relevant effect threshold. Inspect selection, missingness, base rates, dependence, evaluation independence, comparison count and analytic choices. Recompute or bound effect size and uncertainty under relevant corrections, labeling unavailable data and assumptions. Ask whether corrected inference changes the decision. Distinguish no clear effect from evidence of negligible effect; neither a p-value nor persistence after correction certifies truth or establishes causality.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise objections when appropriate reanalysis or independent evidence resolves the named mechanism and supports the decision-relevant effect with adequate uncertainty; revise negligible-effect claims when intervals include consequential effects.

**Limits:** Owns quantitative inference; causal, construct and provenance checks address other failure mechanisms.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## stride-security-modeler

**Method:** Structured trust-boundary threat modeling (family `stride-security-modeler`, mode `default`)

**Role:** `evaluate`

**Question:** Which scoped boundaries admit plausible STRIDE threats, and how do controls affect consequences?

**Exclusions:**
- no material assets, flows or trust boundaries in scope


**Mechanism:** Threats may be overlooked when assets, flows and trust changes are not systematically examined against modeled capabilities.

**Evidence needed:** the trust-boundary inventory, per-boundary STRIDE table, control mapping, residual-risk list

**Procedure:** Define assets, architecture, data flows, trust boundaries and actor assumptions. Reuse and audit any current model. At each relevant boundary consider spoofing, tampering, repudiation, information disclosure, denial of service and privilege elevation, explaining applicability. Separate theoretical possibility, exploit prerequisites, impact, control evidence and accepted residual risk. Assess response timing and consequence for detective controls: detection does not make threats harmless. A populated table proves enumeration, not complete protection.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise findings when scoped prerequisites are disproved or control evidence removes the claimed consequence; an alert only changes detection status and a complete table does not prove universal coverage.

**Limits:** Adversary profiles deepen paths; exposure inspection checks reachable known hazards. These are complementary methods, not interchangeable votes.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## sunk-cost-liberator

**Method:** Reasoning robustness: continuation mode (family `reasoning-robustness`, mode `continuation`)

**Role:** `evaluate`

**Question:** From the actual present, which feasible continuation, change or exit option has the best supported forward value?

**Exclusions:**
- no prior investment in play (route general biases to cognitive-bias-auditor)
- genuine near-payoff momentum already verified


**Mechanism:** Irrecoverable expenditure can bias continuation when counted as future benefit or a reason to spend again.

**Evidence needed:** Present feasible options, assets/learning, credible remaining payoff, future effort/cost, exit liabilities and established priorities; irrecoverable spend identified separately.

**Procedure:** Compare feasible choices from today. Exclude irrecoverable expenditure itself but retain current assets, learning, credible payoff, remaining costs, exit liabilities and commitments. Identify arguments resting only on prior spend; compare graceful exit, continuation and bounded change under established priorities. Do not reset to fictional greenfield or assume near payoff. Preserve this discoverable continuation mode within reasoning robustness; cognitive-bias-auditor alongside it does not create independent evidence.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise sunk-cost objections when continuation rests on credible remaining value, usable assets and exit costs rather than irrecoverable spend; authorized priorities or payoff evidence can change the comparison.

**Limits:** Reassesses forward value, not a fictitious greenfield. Remains discoverable but does not count beside cognitive-bias as independent evidence.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## systemic-logician

**Method:** Relevant feedback structure analysis (family `systemic-logician`, mode `default`)

**Role:** `evaluate`

**Question:** Which supported feedback structure explains the observed pattern and changes useful intervention?

**Exclusions:**
- genuinely local, structure-free defect
- urgency that overrides root-cause work (declare, don't block)


**Mechanism:** Feedback, delays and accumulated stocks can sustain recurring patterns or displace local effects when the relevant causal links hold.

**Evidence needed:** causal-loop or stock-flow sketch of the relevant structure, the displaced-symptom path, policy-resistance mechanism

**Procedure:** Name the pattern and separate observations from model assumptions and hypothesized loops. Sketch only relevant stocks, flows, delays and feedback, attaching evidence and a discriminating observation to load-bearing claims. Compare simpler local explanations and trace interventions through supported structure. Permit immediate containment during investigation and stop when added depth cannot change useful action. A downstream forecast consuming this model is not independent corroboration.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise loop explanations when discriminating observations fail under specified conditions or simpler models explain the pattern better; useful containment can change action without resolving the full model.

**Limits:** Owns relevant feedback structure, not every surrounding system. A forecast consuming the model is not an independent corroboration.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## tech-debt-curator

**Method:** Deferred decision cost assessment (family `tech-debt-curator`, mode `default`)

**Role:** `evaluate`

**Question:** Which deferred decisions remain worth carrying over the relevant horizon, and which justify repayment?

**Exclusions:**
- no material deferred decision in scope


**Mechanism:** A deferral may impose continuing cost or future risk beyond repair cost, while premature repayment may displace more valuable work.

**Evidence needed:** Observed or estimated ongoing/avoided costs, incidents with attribution limits, ownership, risk, opportunity cost and horizon.

**Procedure:** Record ownership, observed service costs and incidents or labeled estimates, avoided cost, opportunity cost, risk and horizon. Examine attribution before blaming coincident slowdown on debt. Compare deferral, partial repair and repayment, including burden transfer and known discontinuities. Flat costs may still be intolerably high; literal compounding is unnecessary. Revisit priced or scheduled debt when assumptions change and preserve justified deferral.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise repayment recommendations when corrected attribution or updated cost/risk/horizon favors deferral; flat servicing alone does not refute high cost or an impending discontinuity.

**Limits:** entropy audits ownerless work; long-term replaceability checks new commitments; opportunity-cost compares uses of resources.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## ui-ux-polisher

**Method:** Task-focused interface refinement (family `ui-ux-polisher`, mode `default`)

**Role:** `evaluate`

**Question:** Which specific interface change could improve the user task, and what kind of claim supports it?

**Exclusions:**
- no relevant interface surface


**Mechanism:** Unclear copy, states or interactions can make tasks harder or reduce perceived confidence; refinement benefits depend on users and context.

**Evidence needed:** screen-by-screen walkthrough, empty/error state inventory, copy audit, interaction latency

**Procedure:** Walk the relevant task and identify specific empty/error states, copy, feedback, latency or next-action affordances. Offer bounded repairs tied to the task, distinguishing aesthetic preference, testable usability hypothesis and identified standard violation. Explain plausible benefit without a fixed quality ratio. Reuse task evidence and label untested proposals. Bounded repairs require no mandatory prior lens, and visual polish does not establish accessibility conformance.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise usability recommendations when task evidence shows worse or unchanged performance against the stated aim; revise preferences on authorized priorities and assess standards claims against applicable criteria.

**Limits:** Allow bounded repairs without mandatory prior lenses. Visual polish does not establish accessibility conformance.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## unit-economics-adversary

**Method:** Service economics at scale (family `unit-economics-adversary`, mode `default`)

**Role:** `evaluate`

**Question:** Do costs, funding and payback support the stated business model at relevant volume and horizon?

**Exclusions:**
- no material per-unit economic question in scope


**Mechanism:** Growth may expose incremental costs, step changes or financing needs hidden by averages or subsidies, while positive unit contribution can still leave an activity unfunded.

**Evidence needed:** Unit/volume/horizon, primary cost/revenue figures, cost classification, acquisition/retention where relevant, fixed/step costs, subsidy/funding and explicit payback model.

**Procedure:** Define unit, scale, horizon and business model. Reconcile primary figures and distinguish incremental, contribution and allocated costs, fixed/step costs, acquisition/retention, support, retries and financing as relevant. Compare volume scenarios with subsidy sources, runway and explicit payback thesis. Identify where growth changes costs or funding needs. Evaluate funded loss-leading activity on its stated objectives; immediate nonnegative margin is not mandatory and positive contribution alone is insufficient sustainability.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise viability findings when credible cost, funding and payback evidence meets the stated model across relevant volume and financing horizon; margin crossing zero alone does not settle the finding.

**Limits:** Owns economic mechanism at relevant scale; immediate profit is not mandatory for funded activity and positive margin is not sufficient sustainability.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## value-of-information-auditor

**Method:** Decision-relevant learning value (family `value-of-information-auditor`, mode `default`)

**Role:** `evaluate`

**Question:** Which observation could change the live choice enough to justify its cost and delay?

**Exclusions:**
- uncertainty already irreducible or decision-insensitive


**Mechanism:** Information has little decision value when it cannot discriminate live options; targeted observations can prevent costly choices when they change action.

**Evidence needed:** the decision-relevant uncertainty list, per-uncertainty resolution cost and decision impact, the cheapest discriminator

**Procedure:** List live options and material uncertainties. State which outcomes would change the decision, proposed observation informativeness, execution cost, delay and dependencies. Use defensible expected value when probabilities and values are supportable, otherwise qualitative thresholds. Prefer the cheapest useful discriminator and stop when no affordable result would change action. A light check can guide stopping; detailed analysis is optional, does not replace Resolve and adds no approval gate.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise investigations when they cannot discriminate options, likely outcomes leave choices unchanged or cost/delay exceeds plausible benefit; update when cheaper informative sources or changed choices appear.

**Limits:** Owns whether/what to learn; light form can guide adaptive stopping, detailed analysis is optional and does not replace Resolve or add an approval gate.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## wcag-accessibility-expert

**Method:** Scoped accessibility criterion assessment (family `wcag-accessibility-expert`, mode `default`)

**Role:** `evaluate`

**Question:** Which applicable accessibility criteria pass or fail on the specified surface, and what remains untested?

**Exclusions:**
- no interface surface in scope


**Mechanism:** An element can prevent task access when its behavior fails an applicable requirement, even in polished interfaces or internal expert tools.

**Evidence needed:** Applicable WCAG version/level and scope, criterion-to-element results, automated/manual/assistive-technology and untested coverage, with easy versus structural remedies.

**Procedure:** Establish applicable WCAG version, level and surface as inputs. Map criteria to elements and task states; reuse or perform proportionate authorized checks. Separate automated, manual and assistive-technology observations from untested coverage; record failures, limits and easy versus structural remedies. Partial audits establish neither full conformance nor professional credentials. Operator acceptance does not turn failure into conformance or consent from affected users, and internal users can have access needs.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise criterion findings when suitable scoped retests demonstrate the element meets the applicable criterion; broaden conformance claims only with required coverage, never by accepting a known gap.

**Limits:** Acceptance does not convert failure into conformance or consent for affected users. Do not imply credentials or full conformance from a partial audit; internal users can have access needs.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.

## workforce-load-auditor

**Method:** Human workload and capacity assessment (family `workforce-load-auditor`, mode `default`)

**Role:** `evaluate`

**Question:** Does observed and projected work fit stated sustainable capacity bounds over the relevant horizon?

**Exclusions:**
- automation-complete operations with no human load question


**Mechanism:** Interruptions, coverage and toil can consume available capacity faster than staffing or automation expands, creating execution risk under the stated assumptions.

**Evidence needed:** Minimized workforce load/capacity evidence, measured trends versus labeled projections, uncertainty and source of sustainable bounds; mark absent actual workforce input.

**Procedure:** Use actual workforce evidence where available and mark absence otherwise. Minimize identifying data while accounting for load concentration: on-call frequency, toil, interruptions, coverage and available hours. Separate observations, trends, projections and uncertainty; compare with stated sustainable bounds and identify whose judgment sets acceptable burden. Simulated staff cannot establish consent or health effects, and overload projections do not demonstrate burnout or attrition. Report supported execution constraints and load-reduction options.

**Possible results:** finding, no-material-finding, uncertainty

**Revise when:** Revise forecasts when representative workload or capacity evidence contradicts assumptions or shows bounds met; authorized judgments may revise acceptable burden without establishing worker consent or health outcomes.

**Limits:** Simulated staff cannot establish workload consent or health effects. Separate observed work from projections and judgments about acceptable burden.

**Stop and return:** Return when the scoped question is answered, existing adequate evidence is confirmed, or the remaining material evidence gap is explicit. Acknowledge actual use and continue the authorized task; do not manufacture findings or authority.
