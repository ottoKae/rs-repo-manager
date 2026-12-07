# {{PROJECT_NAME}}

[中文](README.md) | English

Objective: {{OBJECTIVE}}

Created: {{CREATED_AT}}. This is a project skeleton. Algorithms, data loading, and evaluation are not implemented yet.

## Task and status

| Item | Current record |
|---|---|
| Task and output unit | Specify pixel, polygon, image, or another unit |
| Study area, target time, observation window | Specify retrospective identification or prediction using only available observations |
| Labels and valid time | Record evidence and validity; inventory dates are not annual ground truth |
| Data release and frozen splits | Add release ID, manifest, and train/validation/test references |
| Method, baselines, latest result | Not implemented or run |
| Next task | Record one action and its dependencies |

## Environment and quick start

The research environment has not been selected. Record the actual interpreter, environment file, dependencies, and working directory when implementation starts. Follow existing team tools.

Start with [AGENTS.md](AGENTS.md), [data/SCHEMA.md](data/SCHEMA.md), [sampling](sampling/README.md), and [benchmark](benchmark/README.md). Supporting contract documents are initially in Chinese.

| Operation | Real command and smallest input | Status |
|---|---|---|
| Prepare and inspect samples | Not implemented | Not run |
| Main method and baselines | Not implemented | Not run |
| Evaluate or replay results | Not implemented | Not run |
| Relevant minimal tests | Add actual commands in [tests](tests/README.md) | Not implemented |

Do not replace these rows with commands for files that do not exist.

## Where things belong

| Directory | Purpose |
|---|---|
| configs/ | Parameters and path examples; local configuration is ignored |
| data/ | Contracts and references to original and derived data |
| core/ | Reusable algorithms, readers, and metrics |
| sampling/ | Spatial/time splits and frozen members |
| benchmark/ | Shared evaluation entry points and protocols |
| ablation/ | Single-variable configurations, not copied training scripts |
| tests/ | Reusable tests and small synthetic fixtures |
| docs/ | Plans, methods, data notes, experiment summaries, logs, reviews, and archives |
| outputs/ | Results by run ID, outside Git |

## Data, results, and collaboration

Store real paths in local configuration. Record releases, versions, provenance, indices, and hashes. Keep sensitive coordinates and restricted labels out of public fixtures.

Result summaries should state the release, task, time window, pixel/source/block counts, evaluation roles, metric units, and code version. Do not fill in results before running an experiment.

Report changed files and relevant verification. Update the data contract when structures change; create a new protocol/run when evaluation rules change.

Git tracks code and text, not external-data backups. Git is not initialized unless requested with `--git-init`. Check ignored and staged files before committing. No remote or public license is configured.
