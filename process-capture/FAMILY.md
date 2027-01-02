---
family: process-capture
display_name: Process Capture
skill_count: 21
generated_by: okhp3-skill-cataloger v1.9.0
---

# process-capture

The family includes recurring-task capture and evidence-led reconstruction of a successful one-off alongside the structured process-analysis and publication skills.

This is the operationalized version of "write it down the third time you do something." It doesn't do the recurring task itself — it turns a recognized pattern into either a `docs/BACKLOG.md` entry (not ready yet) or a SKILL.md skeleton (ready now), following the conventions established across the mermaid and linkedin families in this repo.

This skill is also the reason this repo's AGENTS.md index needs to stay current — part of producing a new skeleton is adding its trigger row to the index.

## BPMN files from other tools

To start from a `.bpmn` file that Camunda, Signavio, Bizagi or a similar tool saved, load [okhp3-visual-process-modeling](okhp3-visual-process-modeling/SKILL.md). It opens the file as diagram text and reports what it changed or left out. It also saves a diagram as a `.bpmn` file for those tools. To turn the opened diagram into a written process, continue with [okhp3-bpmn-to-process-narrative](okhp3-bpmn-to-process-narrative/SKILL.md).

## Lineage

The process-capture pattern has earlier ancestry in PathScrib-R and Flowpilot Scribbler — informal process-capture agents that executed fold operations (recurring task → structured artifact) before the SKILL.md format existed. They are provenance, not active components.

`okhp3-recurring-task-capture` is the formalized, SKILL.md-native version of that lineage. The underlying operation — fold recurring work into a portable execution contract — is also what ReFolDec calls a fold. See `refolddec/README.md` and `docs/STACK-POSITION.md`.

<!-- FAMILY_SUMMARY_START -->
The family includes `okhp3-recurring-task-capture` as its meta-layer.
<!-- FAMILY_SUMMARY_END -->

## Skills (21)

<!-- FAMILY_INVENTORY_START -->
*21 skills*

| Skill | Description | Version |
|---|---|---|
| [okhp3-ai-workforce-bench-gate](okhp3-ai-workforce-bench-gate/SKILL.md) | Review an AI automation or headcount-reduction proposal for hidden apprenticeship, succession and... | 0.2.0 |
| [okhp3-as-is-process-capture](okhp3-as-is-process-capture/SKILL.md) | Capture and normalise a current-state process description into a structured as-is process YAML wi... | 0.3.2 |
| [okhp3-bpmn-recoverability-audit](okhp3-bpmn-recoverability-audit/SKILL.md) | Audit a diagram-derived pns.yaml — lacking a companion pir.yaml, typically from okhp3-bpmn-to-pro... | 0.3.4 |
| [okhp3-bpmn-to-process-narrative](okhp3-bpmn-to-process-narrative/SKILL.md) | Reconstruct a traceable draft Process Narrative Specification from a textual process-map diagram.... | 0.2.13 |
| [okhp3-decision-model-authoring](okhp3-decision-model-authoring/SKILL.md) | Author and validate decision models from PNS decision points using DMN-aligned rule tables. Use t... | 0.3.4 |
| [okhp3-elicitation-interviews](okhp3-elicitation-interviews/SKILL.md) | Use an existing Process Intake Record (PIR) to plan interviews and workshops. Check one case with... | 0.8.1 |
| [okhp3-future-state-change-strategy](okhp3-future-state-change-strategy/SKILL.md) | Design a target-state process and a structured change strategy from a gap analysis. Use this skil... | 0.4.1 |
| [okhp3-process-gap-exception-analysis](okhp3-process-gap-exception-analysis/SKILL.md) | Identify deviations, gaps, and exception paths between an as-is process capture and its intended ... | 0.3.2 |
| [okhp3-process-intake-and-scope](okhp3-process-intake-and-scope/SKILL.md) | Document a new business process from a conversation, notes, a photo or a sketch. Establish scope,... | 0.5.3 |
| [okhp3-process-measures-controls](okhp3-process-measures-controls/SKILL.md) | Define process performance measures, KPIs, and compliance controls for a validated PNS. Use this ... | 0.4.1 |
| [okhp3-process-narrative-authoring](okhp3-process-narrative-authoring/SKILL.md) | Author and validate a Process Narrative Specification (PNS) from a PIR and stakeholder register. ... | 0.6.1 |
| [okhp3-process-validation-scoring](okhp3-process-validation-scoring/SKILL.md) | Orchestrate the full V1–V9 validation suite across all BP-SKILL process artifacts and produce a 0... | 0.8.2 |
| [okhp3-process-version-comparison](okhp3-process-version-comparison/SKILL.md) | Compare two or more process records side by side across sites, teams or revisions. Use for differ... | 0.1.5 |
| [okhp3-publication-handoff-packaging](okhp3-publication-handoff-packaging/SKILL.md) | Assemble all validated BP-SKILL process artifacts into a publication-ready bundle with a manifest... | 0.3.2 |
| [okhp3-raci-governance-matrix](okhp3-raci-governance-matrix/SKILL.md) | Generate and validate a RACI matrix and governance responsibility document from a validated PNS. ... | 0.4.2 |
| [okhp3-recurring-task-capture](okhp3-recurring-task-capture/SKILL.md) | Capture a recurring task as either a backlog entry or a new skill skeleton. Use when the user say... | 1.1.1 |
| [okhp3-sipoc-generation](okhp3-sipoc-generation/SKILL.md) | Generate a SIPOC table from a validated PNS. Use this skill when the user needs a high-level proc... | 0.5.1 |
| [okhp3-sop-work-instructions](okhp3-sop-work-instructions/SKILL.md) | Generate Standard Operating Procedures (SOPs) and work instructions from a validated PNS. Use thi... | 0.8.1 |
| [okhp3-stakeholder-and-role-mapping](okhp3-stakeholder-and-role-mapping/SKILL.md) | Derive and validate a structured stakeholder register from a completed Process Intake Record. Use... | 0.5.2 |
| [okhp3-success-reconstruction](okhp3-success-reconstruction/SKILL.md) | Reconstruct a successful one-off and design tests for a repeatable success class. Use for "bottle... | 0.1.0 |
| [okhp3-visual-process-modeling](okhp3-visual-process-modeling/SKILL.md) | Check readiness and choose a diagram type. Use a validated PNS to draw a BPMN process or skill wo... | 0.7.13 |
<!-- FAMILY_INVENTORY_END -->
