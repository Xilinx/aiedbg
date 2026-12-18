<!--
Copyright (C) 2025-2026 Advanced Micro Devices, Inc. All Rights Reserved.
SPDX-License-Identifier: Apache-2.0
-->

# Register address databases

Runtime data is loaded from this package, not the legacy root `device/` mirror.

| Device | Generation / directory | Registers | Source |
| --- | --- | ---: | --- |
| VCK190 | AIE / `aie` | 1,095 | `xaiegbl_params.h` |
| VEK280 | AIE-ML / `aieml` | 1,926 | `xaiemlgbl_params.h` |
| VEK385, PAL | AIE2PS / `aie2ps` | See JSON counts | Existing register-reference conversion |

The AIE and AIE-ML definitions were generated/verified against `aie-rt` commit
`51bf92041dfd3a648e78cbf529d662d75554e92f`, using headers under
`driver/src/global/`. SHA-256:

- `xaiegbl_params.h`: `eb6060c348057e446e40407ae82ab0064109af1c52dd84ff2ba70b3e1237b3cb`
- `xaiemlgbl_params.h`: `b1a14242e66c138b03f5b51fbe790b9b4f2fd2784d516d23354830f8e07d78a4`

The existing AIE-ML JSON matches this source exactly. To reproduce both datasets
from the aiedbg repository root, replacing `/path/to/aie-rt` as appropriate:

```bash
python3 tools/gen_regdb_aiert.py /path/to/aie-rt/driver/src/global/xaiegbl_params.h \
  XAIEGBL aie src/aiedbg/device/data/aie
python3 tools/gen_regdb_aiert.py /path/to/aie-rt/driver/src/global/xaiemlgbl_params.h \
  XAIEMLGBL aieml src/aiedbg/device/data/aieml
```

Register offsets are tile-relative. Preserve driver spelling: Gen1 uses names
such as `coresta`, `corectrl`, `corepc`, and `dmas2mmsta`; AIE-ML uses names such
as `core_status`, `core_control`, and `core_pc`. Lookup ignores underscores and
case and supports fuzzy search; inspect the returned match/score before writes.
Masks, widths, and field reset values are excluded from the address tables.
Memory-region base definitions are retained, as in the existing AIE-ML tables.

```bash
aiedbg -d vck190 reg lookup core coresta
aiedbg -d vck190 reg lookup core corepc
aiedbg -d vek280 reg lookup core corestatus
aiedbg -d vek280 reg lookup mem_tile lock0_value
```

Gen1 has core tiles starting at row 1 and no memory tiles. AIE-ML has memory
tiles at rows 1–2 and core tiles starting at row 3. `faddr` uses Gen1's 23/18
column/row shifts and AIE-ML/AIE2PS's 25/20 shifts, as defined in
`driver/src/lite/xaie_lite_hwcfg.h`.

These tables enable named address lookup; they do not add Gen1/AIE-ML event-name
decoding or new hardware transport/board-dump support. Those generations return
raw register values without using the AIE2PS event-name map.

Source headers carry SPDX `MIT`; see [aie-rt-LICENSE.txt](aie-rt-LICENSE.txt).

The generator also writes MIT `.license` sidecars for each output JSON. Keep
these beside the data files when copying or redistributing them.
