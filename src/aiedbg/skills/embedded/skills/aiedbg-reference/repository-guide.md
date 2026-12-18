<!--
Copyright (C) 2025-2026 Advanced Micro Devices, Inc. All Rights Reserved.
SPDX-License-Identifier: Apache-2.0
-->

# Repository and debugging guide

Use this reference for connection setup, initial diagnosis, or changes to aiedbg
itself. Device geometry, register offsets, backend selection, and CLI grammar
are in [SKILL.md](SKILL.md); board-specific walkthroughs live in the shared tier.
Paths below are relative to the standalone aiedbg root (`tool/aiegdb/` in AIEHLC).

## Setup and connection diagnosis

From the standalone checkout, install with `python3 -m pip install -e .`, or put
`$PWD/bin` on PATH to use its sources with already-installed dependencies.
For development use `python3 -m pip install -e '.[dev]'`. Vitis/XSDB is required
for JTAG; farm access is needed only when using the lab deployment infrastructure.
Use the site's Vitis environment and license configuration, not hard-coded hosts.

Deploying an application and inspecting an already running one are separate steps.
For a VEK280 deployment, for example:

```bash
aiedbg-deploy --board vek280-4 --boot-bin /path/to/BOOT.BIN \
  --customer-elf /path/to/application.elf --keep-alive
```

A TCP session additionally needs the board debug-server firmware and a reachable
proxy or board endpoint. `aiedbg-setup` configures that path. VEK385 hardware uses
XSDB directly; do not deploy the VEK280 debug-server ELF to it. Deployment is
unnecessary when attaching to an application already running on the board.

Prefer an explicit target and device when diagnosing connection problems:

```bash
aiedbg -t xsdb://HOST:3121 -d vek385 tile list
aiedbg -t baremetal://PROXY:15555 -d vek280 tile list
```

`AIEDBG_TARGET` supplies a default target. The TCP proxy alternative uses
`AIEDBG_PROXY_HOST` and `AIEDBG_PROXY_PORT`. A typical TCP path is client → farm
proxy (15555) → board debug server (5555); XSDB uses hw_server (3121).
`nc -vz HOST PORT` checks reachability, not whether the debug protocol is working.
Then try `tile list` on the intended target. Check `which aiedbg` and the imported
package path when behavior disagrees with the checkout. Simulator-mode geometry
can be listed without a live socket, so that alone is not a connectivity test.

## Initial hardware diagnosis

Use a current, identified session; follow `session-provenance` in the debug UI.
With `AIEDBG_TARGET` set to the intended endpoint:

```bash
aiedbg --json -d vek385 tile list
aiedbg --json -d vek385 scan cores
aiedbg --json -d vek385 scan dma
aiedbg --json -d vek385 reg read 0 3 corestatus
aiedbg --json -d vek385 reg read 0 3 eventstatus0
aiedbg --json -d vek385 mem read 0 3 0x0 16
```

Survey the array when needed, then narrow reads to anomalous tiles; an array-wide
JTAG scan occupies the link throughout. Use `--json` for automation, retaining
raw register values alongside decoded interpretations. Keep JSON output fields
stable when modifying commands (`docs/cli/reference.md` describes their shapes).
Resolve device-specific offsets before interpreting events; a register address
or event meaning from one AIE generation is not a universal diagnostic.

A reset-looking core state (for example, `core_status_reg: 2`) is not proof of
success. Working and broken runs can have identical register patterns. Correlate
UART/application output, completion signals, event status, and memory contents.
The known-bug examples in `docs/debugging/testkernel-scenarios.md` are observations
from specific applications, not a required healthy state for every program.

For a hung board, `aiedbg-boarddump --board LAB_HOST --out hang_dump` captures
registers and memories for replay. It halts the host by default; `--no-halt`
disables that and `--no-mem` captures registers only. Direct connection:
`aiedbg-boarddump -t xsdb://HOST:3121 --device vek385 --out hang_dump`.
See `docs/commands.md` for replay targets, DDR capture, and memory-only capture.
The installed command is `aiedbg-boarddump`, not `aiedump`.

## Implementation map and invariants

| Path under `src/aiedbg/` | Responsibility |
|---|---|
| `device/` | Geometry, tile enumeration, register names, packaged JSON |
| `transport/` | TCP, XSDB/JTAG, simulator, and read-only replay I/O |
| `decode/` | Register and event interpretation without target I/O |
| `api.py` | Programmatic surface shared by callers |
| `cli/` | Command dispatch, discovery, live terminal views |
| `deploy/` | Board setup, farm orchestration, TCP proxy |
| `callstack/` | Host and tile callstack reconstruction |
| `mcp/`, `debugui/` | MCP tools, browser daemon, diagnostics |
| `skills/` | Shared and embedded debugging knowledge shipped in the package |

Firmware and its prebuilt ELF live under `firmware/`; developer/lab scripts live
under `tools/`. Keep register JSON resolution in `aiedbg.device.regdata`, so both
checkouts and wheels work:

```python
from aiedbg.device import data_dir, load_json
data_dir("aie2ps")
load_json("aie2ps", "core_mem_module_events.json")
```

Preserve both module/installed invocation and direct script invocation:

```bash
python3 -m aiedbg.debugui.schedule_debug_server --help
python3 src/aiedbg/debugui/schedule_debug_server.py --help
```

Script entry points import a sibling `_bootstrap` when `__package__` is empty.
It locates the package root and puts it first on `sys.path`. Use absolute
`aiedbg.*` imports; keep bootstrap copies identical. `tests/test_script_mode.py`
checks these constraints. Every `[project.scripts]` command also needs a matching
`bin/` symlink to `aiedbg-entry`; `tests/test_bin_wrappers.py` checks the wrappers.

## Validation

```bash
python3 -m pytest
python3 -m pytest tests/debugui -v
python3 -m pytest tests/deploy/test_farm_staging.py -v
PYTHONPATH=src python3 tools/check_skills.py
```

The suite adds `src` to its import path. Some tests require external tools or
fixtures: Node for browser code, gcc/Cython for decoder parity, AIEHLC runtime
sources for cross-repository checks, and `AIEDBG_TESTKERNEL_WORK` for the matching
external testkernel build. Report skips and distinguish local tests from actual
hardware validation.
