# DESK Avatar v2

**An offline cybersecurity study and assessment documentation workspace for macOS and Kali Linux.**

DESK Avatar brings together a searchable technical reference library, structured methodology, local study profiles, checklists, mission notes, and reporting in a single browser-based workspace. It is designed for self-directed learning and documentation in authorized training environments.

## Highlights

- **3,091 reference entries:** searchable offline documentation with categories, phases, and a command palette.
- **Structured methodology:** outlines, checklists, filters, and technical reference guides.
- **Profile management:** local, persistent study profiles and contextual variables.
- **Mission workspace:** observations, progress tracking, evidence organization, snapshots, and reporting.
- **Offline architecture:** a Python HTTP server, HTML/CSS/JavaScript interface, and local SQLite storage.
- **Cross-platform launchers:** macOS and Kali Linux, with development tests and migration utilities.
- **Local-first design:** no external service is required for normal operation; the application does not automatically execute the documented security tools.

## Technology stack

| Layer | Technology |
| --- | --- |
| Frontend | HTML5, CSS, JavaScript |
| Backend | Python 3 |
| Persistence | SQLite |
| Runtime | Local HTTP server |
| Platforms | macOS, Kali Linux |
| Development | Python and Node.js tests; optional Playwright browser tests |

## Getting started

Requirements: Git, Python 3, Bash, and a modern web browser. Node.js and Playwright are optional for additional development tests.

```bash
git clone https://github.com/aabdelbariee/DESK-Avatar.git
cd DESK-Avatar
```

Run on macOS:

```bash
bash LANCER_AVATAR_MAC.command
```

Run on Kali Linux:

```bash
bash LANCER_AVATAR_KALI.sh
```

Open [http://127.0.0.1:8766/](http://127.0.0.1:8766/) in your browser. Stop the server with Ctrl+C. Review the migration documentation before importing data from earlier versions.

## Repository structure

| Path | Purpose |
| --- | --- |
| `index.html` | Main workspace |
| `mission.html` | Mission documentation and tracking interface |
| `server.py` | Local HTTP service and persistence |
| `methodology_backend.py` | Methodology and checklist support |
| `mission_backend.py` | Mission data support |
| `workbench_backend.py` | Workspace backend |
| `assets/` | Frontend styles, scripts, and static assets |
| `branding/` | Project visual assets |
| `guides/` | Reference guides |
| `originaux/` | Preserved original documentation |
| `tests/` | Development and regression tests |
| `Specifications/` | Project specifications |

## Documentation

- [Getting started (French)](README_DESK_AVATRA_V2.md)
- [Dynamic edition](README_AVATAR_DYNAMIQUE_FR.md)
- [Methodology and checklists](README_METHODOLOGIE_FR.md)
- [Paths, filters and guides](README_PATHS_FILTRES_GUIDES.md)
- [Security model and limitations](SECURITE_ET_LIMITES.md)

Existing French documentation, audit reports, manifests, launchers, tests, and source files are preserved.

## Privacy and security

The service is intended to run on the loopback interface only. The `.local_data/` directory, local databases, credentials, caches, and machine-specific runtime artifacts must not be committed. Some local data and exports may contain unencrypted information; protect them appropriately.

Use this project solely for lawful, authorized study and assessment documentation. It is not an official OffSec product, and no claim of exam approval or compatibility with current exam rules is made. Verify applicable policies independently.

## Testing

Development and regression test scripts are available in the repository. Follow the existing test documentation and run them in an isolated development environment. This repository import does not constitute independent verification that every historical reference or application feature works.

## Author and licensing

Maintained by [aabdelbariee](https://github.com/aabdelbariee).

No open-source license has been declared. Third-party documentation and assets retain their respective rights. This repository is intended to remain private unless ownership, permissions, and attribution have been reviewed.
