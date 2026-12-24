# Type selection matrix

All 35 diagram types of Mermaid 13. A test in the owning repository compares this table with Mermaid, so a new version cannot leave it behind unnoticed.

"Write" is the first word that draws in every version from "Since" on. Mermaid 13 also accepts the plain names (`architecture`, `sankey`), but older hosts do not.

| Type | Write | Since | Use |
|---|---|---|---|
| Flowchart | `flowchart` | 10 | Core. The default for processes and anything that branches |
| Sequence Diagram | `sequenceDiagram` | 10 | Core. Who sends what to whom, in order |
| Class Diagram | `classDiagram` | 10 | `okhp3-mermaid-data` |
| State Diagram | `stateDiagram-v2` | 10 | Core. The life of one thing, such as an order |
| ER Diagram | `erDiagram` | 10 | `okhp3-mermaid-data` |
| User Journey | `journey` | 10 | Core. How a person experiences the steps |
| Gantt Chart | `gantt` | 10 | Core. Tasks on a calendar |
| Pie Chart | `pie` | 10 | Excluded. A sentence with the numbers says more |
| Quadrant Chart | `quadrantChart` | 10 | Core. Placing options on two scales |
| Requirement Diagram | `requirementDiagram` | 10 | Core. Requirements, and what satisfies or verifies them |
| Git Graph | `gitGraph` | 10 | Excluded, except to explain a branching model |
| C4 Diagram | `C4Context` | 10 | `okhp3-mermaid-architecture` |
| Mindmap | `mindmap` | 10 | Core. Ideas under one topic, without an order |
| Timeline | `timeline` | 10 | Core. Events in time without durations |
| ZenUML | `zenuml` | 13.0.0 | Use `sequenceDiagram`. ZenUML draws only in Mermaid 13 or with a plugin |
| Sankey Diagram | `sankey-beta` | 10.3.0 | Core. Quantities that split and merge |
| XY Chart | `xychart-beta` | 10.6.0 | Excluded. Use a charting tool, unless the chart must live in Markdown |
| Block Diagram | `block-beta` | 10.8.0 | `okhp3-mermaid-architecture` |
| Packet Diagram | `packet-beta` | 11.0.0 | `okhp3-mermaid-architecture` |
| Kanban | `kanban` | 11.4.0 | Core. The state of work now. For how work flows, use `okhp3-mermaid-bpmn` |
| Architecture | `architecture-beta` | 11.1.0 | `okhp3-mermaid-architecture` |
| Radar Chart | `radar-beta` | 11.6.0 | Core. One or a few things rated on the same scales |
| Treemap | `treemap-beta` | 11.8.0 | Core. Parts of a whole, with sizes |
| Venn Diagram | `venn-beta` | 11.13.0 | Core. What two or three groups share |
| Ishikawa (Fishbone) | `ishikawa-beta` | 11.13.0 | Core. Possible causes of one problem |
| Wardley Map | `wardley-beta` | 11.14.0 | Core. Parts of a value chain and how mature they are |
| Tree View | `treeView-beta` | 11.14.0 | Core. Folders and other plain trees |
| Event Modeling | `eventmodeling` | 11.15.0 | `okhp3-mermaid-architecture`. Commands, events and views over time |
| Cynefin Framework | `cynefin-beta` | 11.16.0 | Core. Sorting problems by how predictable they are |
| Railroad Diagram | `railroad-ebnf-beta` | 11.16.0 | `okhp3-mermaid-data`. The grammar of a language or format |
| Swimlane Diagram | `swimlane-beta` | 11.16.0 | `okhp3-mermaid-bpmn`. Who does which step |
| Use Case Diagram | `usecase-beta` | 12.0.0 | Core. What a system does for whom, before the process is known |
| Agentflow | `agentflow-beta` | 12.0.0 | Core. Steps, tools and decisions of an AI agent |
| JSON & YAML | `json` | 13.0.0 | `okhp3-mermaid-data`. A JSON or YAML document as boxes |
| Mermaid Version | `info` | 10 | Excluded. It prints the Mermaid version of the host |

## Choosing

1. Ask what the reader has to decide, and pick the type that shows it. "Who is waiting for whom" is a swimlane. "What happens when the payment fails" is a sequence.
2. Check the host. If its Mermaid is older than "Since", the reader sees an error. When the version is unknown, stay with types marked 10.
3. If two types fit, take the more common one. More people can read and change a flowchart.
4. When a type is excluded and the user asks for it by name, draw it. Say once what would show the point better.

## Requirements first

| You have | Draw | Next |
|---|---|---|
| Interview notes about needs | Use case, or requirement | Confirm the scope |
| Agreed steps and roles | `okhp3-mermaid-bpmn` | Confirm the exceptions |
| Things and their properties | `okhp3-mermaid-data` | Confirm the relationships |
| Systems and who runs them | `okhp3-mermaid-architecture` | Confirm the boundaries |

A diagram that looks finished makes people stop asking. If facts are missing, list the open questions first.
