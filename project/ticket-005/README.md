# Ticket 005: Fix pytest collection failure and bound pytest discovery

- **ID**: ticket-005
- **Owner**: minimax
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-09

## Goal and scope

Make `pytest --collect-only` complete for this repository so the koru health
probe reports a clean repository instead of a collection failure.

Root cause: `weboql/main.py` imports `oqlos.shared._endpoint_helpers` - a private
module of the sibling `oqlos` distribution - at module scope. The installed
`oqlos` namespace on this host is split (the `oqlos-core` wheel ships an empty
`oqlos/shared/__init__.py` that shadows the source tree, and the helper also
depends on `oqlos.errors`), so the module is unimportable and every pytest
collection that imports the app aborts with exit code 2.

In scope:

- `weboql/main.py` - treat the shared HTML helper as an optional dependency.
- `weboql/api/html_pages.py` - local equivalent of the shared helper.
- `pyproject.toml` - bound pytest discovery to `tests/`.
- `tests/test_schema_api.py` - build the test client in a fixture.

Out of scope: the `oqlos` distribution packaging defect, and the module-level
`import oqlos.hardware` in `weboql/api/plugins_api.py`.

## Acceptance criteria

- [x] AC-01: `python3 -m pytest --collect-only -q` exits 0 with no collection error.
- [x] AC-02: Importing `weboql.main` no longer requires `oqlos.shared._endpoint_helpers`.
- [x] AC-03: Pytest discovery is bounded to `tests/`.
- [x] AC-04: No test is removed or disabled; the collected test set is unchanged.
- [x] AC-05: `./project/governance-check.sh` passes.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.
