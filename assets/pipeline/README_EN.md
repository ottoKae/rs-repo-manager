# {{PROJECT_NAME}}

[中文](README.md) | English

Objective: {{OBJECTIVE}}

Created: {{CREATED_AT}}. This is a data-pipeline skeleton. Reading, production, and acceptance entry points are not implemented yet.

## Current status

| Item | Current record |
|---|---|
| Product, region, time coverage | Separate observation time from processing version |
| Original, native archive, derived product | Record authoritative storage, catalog type, and parent version |
| Configuration, run, delivery | Record plan/run ID, state root, actual delivery root, and receipt |
| Implementation and real acceptance | Not implemented; directory presence does not prove delivery |
| Next task and dependencies | Record one action |

## Environment and entry points

Record the interpreter/environment file, working directory, actual CLI, and configuration. Mark unavailable commands as not implemented.

| Operation | Actual entry and minimal input | Side effects and evidence |
|---|---|---|
| Read an existing product | Not implemented | To be recorded |
| Bounded production and recovery | Not implemented | Record writes/network access and append/replace/resume rules |
| Structure and delivery verification | Not implemented | Record requested/completed/failed/missing counts |
| Downstream small-window read | Not implemented | Record real sample and consumer version |

Check implementation before treating `doctor`, `dry-run`, or `validate` as read-only.

## Navigation

- [data/SCHEMA.md](data/SCHEMA.md): grids, units, masks, product identity, and reader contract.
- [src/README.md](src/README.md): production and reader code under the actual package name.
- [configs/](configs/): parameters and path examples; configuration changes do not automatically preserve resume compatibility.
- [tests/README.md](tests/README.md): public tests, producer fixtures, and consumer integration.
- [docs/README.md](docs/README.md): plans, contracts, records, and archives.
- [outputs/README.md](outputs/README.md): run and acceptance artifacts; shared data stays in its designated store.

Supporting contract documents are initially in Chinese. Git tracks code, configurations, contracts, and small fixtures. Store large products separately with restore references. No Git remote or public license is configured.
