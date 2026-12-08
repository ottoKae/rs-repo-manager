<p align="center">
  <img src="assets/logo.svg" width="224" height="189" alt="RS Repo Manager — project folder, data grid and connected repository nodes">
</p>

<p align="center"><a href="README.md">中文</a> · English</p>

<p align="center">
  <strong>Remote-sensing projects, from setup to archive.</strong><br>
  Clear code entry points. Explicit data contracts. Traceable experiments.
</p>

<p align="center">
  <a href="SKILL.md"><img src="https://img.shields.io/badge/Agent-Skill-042566" alt="Coding-agent skill"></a>
  <a href="#three-common-tasks"><img src="https://img.shields.io/badge/Profiles-Research%20%2B%20Pipeline-FE7402" alt="Research and data-pipeline templates"></a>
  <a href="#run-the-tools-yourself"><img src="https://img.shields.io/badge/Tools-Python%20stdlib-3776AB" alt="Tools built with the Python standard library"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-Apache%202.0-042566" alt="Apache License 2.0"></a>
</p>

<p align="center"><a href="#easiest-way-ask-your-agent">Ask your agent</a> &nbsp;·&nbsp; <a href="#enable-the-skill">Enable the skill</a> &nbsp;·&nbsp; <a href="#run-the-tools-yourself">Run the tools</a></p>

---

**RS Repo Manager is a remote-sensing repository-management skill for Codex and other coding agents.** Describe your task in natural language to create, inspect, or organize research and data-pipeline repositories using the records already in your project.

Use it to start a project or inspect and organize an existing one. Two small scripts create a project skeleton and inventory a repository. The agent handles requested file moves, documentation updates, and experiment archiving.

It does not provide a classification model. Asking it to organize a repository does not automatically start downloads, training, or a GitHub push.

## What initialization creates

Choose **algorithm research (`algorithm`, the default)** or a **data pipeline (`pipeline`)** when starting a project. These trees show the actual initializer output; explanatory `README.md` files inside subdirectories are omitted.

**Research template** · For classification, regression, segmentation, and change detection, organized around data, core methods, sampling, benchmarks, and ablations.

```text
forest-study/
├── README.md                 # Objectives, current status, and entry points
├── README_EN.md              # English project guide
├── AGENTS.md                 # Agent collaboration rules and boundaries
├── .gitattributes            # Line endings and binary-file handling
├── .gitignore                # Data, outputs, and local configuration rules
├── configs/
│   └── paths.example.json    # Example data and output paths
├── data/
│   ├── SCHEMA.md             # Shapes, units, grids, labels, and indices
│   ├── raw/                  # Raw-data location notes; originals stay read-only
│   └── processed/            # Derived-data and version notes
├── core/                     # Reusable algorithms, readers, and metrics
├── sampling/                 # Sampling, spatial/temporal splits, member lists
├── benchmark/                # Shared evaluation protocol for methods and baselines
├── ablation/                 # Single-factor experiments and configuration notes
├── tests/                    # Test source and small synthetic fixtures
├── docs/                     # Methods, plans, logs, and archive navigation
└── outputs/                  # Artifacts by run-id; artifacts excluded from Git
```

Initialization creates directories, documentation, and an example path configuration. **Models, data loading, sampling, and evaluation code still need to be implemented**; directories such as `core/` initially contain only guidance. Shared data stays at its existing root and is referenced through configuration.

<details>
<summary><strong>Data-pipeline template · Expand to view the initial structure</strong></summary>

With `--profile pipeline`, `src/` holds production and reading modules, alongside configuration, data contracts, tests, and run records.

```text
native-cube/
├── README.md                 # Products, status, and production/reading entry points
├── README_EN.md              # English project guide
├── AGENTS.md                 # Data, execution, and delivery rules
├── .gitattributes            # Line endings and binary-file handling
├── .gitignore                # Data, outputs, and local configuration rules
├── configs/
│   └── paths.example.json    # Example data and output paths
├── data/
│   ├── SCHEMA.md             # Product identity, grids, units, and reading contract
│   ├── raw/                  # Original sources and archive locations
│   └── processed/            # Derived products and parent-version notes
├── src/                      # Production and readers under the actual package name
├── tests/                    # Structural checks and consumer integration tests
├── docs/                     # Plans, contracts, records, and archive navigation
└── outputs/                  # Run and acceptance artifacts; excluded from Git
```

The pipeline template also starts with guidance and configuration; production, reading, and validation entry points remain to be implemented.

</details>

See the [research template](assets/repository/README.md), [pipeline template](assets/pipeline/README.md), or [initialization commands](#run-the-tools-yourself). Existing projects keep their actual package names, data locations, and entry points, with changes tailored to the task.

## Easiest way: ask your agent

Replace “project path” with your repository location:

> Use $rs-repo-manager to inspect “project path”. Explain what it does, where its data and code entry points are, and the three most useful fixes. Inspect first; do not change files.

> Use $rs-repo-manager to organize “project path”. Clarify its README, data formats, execution entry points, and experiment records. Preserve raw data, frozen results, and my uncommitted changes.

> Use $rs-repo-manager to create a short-rotation plantation research project. Start with the directory skeleton and input/output contracts. Mark functions that are not implemented yet.

> Use $rs-repo-manager to archive the specified experiment, preserving links between inputs, code, configuration, results, and replay instructions.

Provide the **target path and what you want done**. The agent should first read environment, data, and command information already in the project. Say “plan only” for a plan, or “start organizing” for execution.

## Enable the skill

This workspace discovers the skill at `.agents/skills/rs-repo-manager/SKILL.md`. Do not install a second copy in your user directory. If it is missing from a new session, ask the agent to read [SKILL.md](SKILL.md) directly or reopen the session.

For another workspace, place the complete skill package in a discovery directory supported by your client. Copying this README alone does not install the skill.

## Three common tasks

| Your task | What happens | What you get |
|---|---|---|
| Start a project | Choose a research or data-pipeline template, preview it, then create it | README, AGENTS, data contract, configuration example, and directory skeleton |
| Inspect a project | Read declared evidence first; inventory all files and Git when needed | Data and code references, existing verification records, and missing items |
| Organize or archive | The agent checks dependencies, makes requested changes, and verifies relevant entry points | Clear documentation and paths, traceable experiment records, and actual verification results |

The research template supports classification, regression, segmentation, and change detection. The pipeline template supports data production, reading, and derivation. Existing repositories keep their actual package names and structure.

## Run the tools yourself

The tools use the Python standard library. **Python 3.11+ is recommended** for built-in TOML support. Older versions report that the TOML reader is unavailable. Git initialization and status checks require Git.

Run these PowerShell examples from your workspace root and replace the example paths:

```powershell
$skillRoot = '.agents/skills/rs-repo-manager'

# 1. Quick evidence check, without walking historical outputs
py -3 -X utf8 "$skillRoot/scripts/audit_repository.py" './methods/example-repository' --evidence-only

# 2. Full inventory when you need directory sizes and Git status
py -3 -X utf8 "$skillRoot/scripts/audit_repository.py" './methods/example-repository'

# 3. Preview a research project; remove --dry-run to create it
py -3 -X utf8 "$skillRoot/scripts/init_repository.py" './forest-study' --name forest-study --objective 'Identify short-rotation plantations' --profile algorithm --dry-run

# For a data pipeline, replace --profile algorithm with --profile pipeline
```

On macOS/Linux, use the same scripts:

```bash
skill_root="/path/to/rs-repo-manager"
python3 "$skill_root/scripts/audit_repository.py" /path/to/project --evidence-only
python3 "$skill_root/scripts/init_repository.py" ./forest-study --name forest-study --objective "Identify short-rotation plantations" --profile algorithm --dry-run
```

Initialization accepts only a new or empty directory. Add `--git-init` to create a local Git repository without configuring a remote. Model and data-loading entry points start as “not implemented”; a skeleton is not a working training pipeline.

## Read the inspection report

The audit prints JSON by default. Use `--output` to save a new report. Its parent directory must exist; old reports are not overwritten.

| Report value | Meaning |
|---|---|
| `metadata_read` | Fields or array headers were read; pixel values have not been validated |
| `unresolved` | Missing files, missing fields, unreadable inputs, and other items to address |
| `registered_not_executed` | A command was recorded but was not run during this audit |
| `historical_receipt_not_reexecuted` | An earlier verification record was found but not rerun |
| `no_adapter` | No project evidence map was found; read the README or provide a map |

Built-in maps provide navigation for S1/S2/AEF-GRiTS, GRiTS-Resolver, and AEF_emb2ts_map. Other projects still support full inventory. To link specific evidence automatically, supply `--evidence-map`; see the [mapping guide](references/evidence-adapters.md). A map points to original records rather than replacing them.

`--evidence-only` does not inspect Git. In a full report, `complete` describes directory enumeration, not data quality or algorithm correctness.

**Reports may contain local paths and fields from original records. Keep them private and redact them before sharing.** Shared templates contain no personal accounts, server addresses, or credentials. Store local maps in ignored `*.local.json` files.

## What an organized project should make clear

- README: objective, status, environment, a real minimal command, and the next task.
- Data contract: shapes, axis order, units, grids, masks, label validity, and member indices.
- Code: real entry points, reusable modules, and active versus frozen implementations.
- Experiments: input versions, splits, configurations, predictions, metrics, and replay instructions.
- Documents: entry points for plans, methods, logs, and historical records.

See the [research template](assets/repository/README.md), [pipeline template](assets/pipeline/README.md), [naming guide](references/naming-and-readme.md), and [organization and archiving guide](references/existing-and-archive.md). Detailed supporting references are currently in Chinese.

## Weekly ten-minute check

- Can you still find the README entry points and current data release?
- Does each new experiment link to configuration, splits, code, and results?
- Are one-off scripts in their owning diagnostic directories?
- Are raw data, disposable tests, and scientific outputs kept distinct?
- Did Git accidentally pick up large files, personal information, or unrelated changes?
- Do ignored results have the necessary backup and restore instructions?

Fix the one to three issues that most affect reproducibility. A weekly check does not require a refactor or model rerun. Ponytail can help review and simplify implementation when useful; this skill does not require it or another management framework.

## Maintain the skill

`SKILL.md` is the agent entry point; `scripts/` holds tools; `assets/` holds templates; `references/` holds supporting guides; `tests/` checks real tool behavior. Local Git tracks skill source. Disposable tests and inspection reports stay outside version control.

```powershell
$testRunId = Get-Date -Format 'yyyyMMddHHmmss'
py -3 -X utf8 .agents/skills/rs-repo-manager/tests/test_repository_tools.py --run-dir ".tmp/tests/rs-repo-manager/$testRunId" -v
```

Use a new, dedicated test directory. Keep source tests separate from real-data acceptance records. The skill has no upload or remote-publishing function.

## License

This tool uses the [Apache License 2.0](LICENSE). Its license applies to this skill package; it does not automatically change the licenses of managed projects or datasets.
