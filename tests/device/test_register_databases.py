# Copyright (C) 2025-2026 Advanced Micro Devices, Inc. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0

"""Generation-specific addresses from aie-rt, including bank and decoder routing."""
import json
import runpy
import subprocess
import sys
from pathlib import Path

import pytest

from aiedbg.api import resolve_register_address
from aiedbg.device.regaddr import addr, faddr, load_registers
from aiedbg.device.regdata import data_dir

ROOT = Path(__file__).resolve().parents[2]


@pytest.mark.parametrize('device,scope,name,offset', [
    ('vck190', 'core', 'coresta', 0x32004),
    ('vck190', 'core', 'corepc', 0x30280),
    ('vck190', 'core', 'coresp', 0x302A0),
    ('vck190', 'memory', 'dmas2mmsta', 0x1DF00),
    ('vek280', 'core', 'corestatus', 0x32004),
    ('vek280', 'core', 'core_pc', 0x31100),
    ('vek280', 'core', 'core_sp', 0x31120),
    ('vek280', 'shim', 'column_clock_control', 0xFFF20),
    ('vek280', 'mem_tile', 'lock0_value', 0xC0000),
    ('vek385', 'core', 'corestatus', 0x38004),
    ('pal', 'core', 'corestatus', 0x38004),
])
def test_driver_register_addresses(device, scope, name, offset):
    match = addr(device, scope, name)
    assert match['score'] == 1.0
    assert int(match['offset'], 16) == offset


def test_vck190_first_rows_are_core_tiles_with_gen1_address_shifts():
    for row in (1, 2, 8):
        result = faddr('vck190', 4, row, 'coresta')
        assert result['module'] == 'aie_core_module'
        assert result['tile_type'] == 'tile'
        assert result['full_addr'] == 0x20000000000 + (4 << 23) + (row << 18) + 0x32004
    assert faddr('vck190', 0, 0, 'timctrl')['tile_type'] == 'shim'
    assert 'mem' not in load_registers('vck190')[0]


def test_vek280_resolves_memory_tiles_separately_from_cores():
    assert faddr('vek280', 1, 1, 'lock0_value')['module'] == 'aieml_mem_tile_module'
    assert faddr('vek280', 1, 2, 'lock0_value')['tile_type'] == 'mem'
    core = faddr('vek280', 1, 3, 'core_status')
    assert core['tile_type'] == 'tile'
    assert core['full_addr'] == 0x20000000000 + (1 << 25) + (3 << 20) + 0x32004


@pytest.mark.parametrize('device,row,name', [
    ('vck190', 1, 'evtsta0'), ('vek280', 3, 'event_status0'),
])
def test_new_named_addresses_do_not_enable_aie2ps_event_decoder(device, row, name):
    offset, decoder = resolve_register_address(0, row, name, device)
    assert offset in (0x14200, 0x34200)
    assert decoder is None
    assert resolve_register_address(0, row, hex(offset), device) == (offset, None)


def test_existing_aie2ps_decoder_remains_enabled():
    assert resolve_register_address(0, 3, 'eventstatus0', 'vek385')[1] == 'core'


@pytest.mark.parametrize('device,scope,name', [
    ('vck190', 'core', 'coresta'), ('vek280', 'core', 'corestatus'),
])
def test_offline_cli_uses_new_databases(device, scope, name):
    result = subprocess.run(
        [str(ROOT / 'bin/aiedbg'), '--json', '-d', device, 'reg', 'lookup', scope, name],
        capture_output=True, text=True, check=True)
    output = json.loads(result.stdout)
    assert '0x00032004' in result.stdout
    assert output


def test_generator_supports_mixed_gen1_and_modern_definitions(tmp_path):
    generator = runpy.run_path(str(ROOT / 'tools/gen_regdb_aiert.py'))
    header = tmp_path / 'params.h'
    header.write_text('''#define XAIEGBL_CORE_CORESTA 0x00032004
#define XAIEGBL_CORE_CORESTAWID 32
#define XAIEGBL_CORE_CORESTAMSK 0x000FFFFF
#define XAIEGBL_CORE_CORESTA_ENABLE_MASK 0x1
#define XAIEGBL_CORE_CORESTA_ENABLE_DEFVAL 0x0
#define XAIEGBL_MEM_DMAS2MMSTA 0x0001DF00
#define XAIEGBL_MEM_DMAS2MMSTAWID 32
#define XAIEGBL_PL_TIMCTRL 0x00034000
#define XAIEGBL_PL_TIMCTRLWID 32
#define XAIEGBL_NOC_DMACTRL 0x0001D140
#define XAIEGBL_NOC_DMACTRLWID 32
#define XAIEGBL_CORE_MODULE_ERROR_HALT_EVENT 0x00032034
#define XAIEGBL_CORE_MODULE_ERROR_HALT_EVENT_MASK 0x7F
''')
    parsed = generator['parse'](header, 'XAIEGBL')
    assert parsed == {
        'core_module': [('coresta', 0x32004), ('error_halt_event', 0x32034)],
        'memory_module': [('dmas2mmsta', 0x1DF00)],
        'pl_module': [('timctrl', 0x34000)],
        'noc_module': [('dmactrl', 0x1D140)],
    }
    assert set(generator['build'](parsed, 'aie')) == {'aietile.json', 'aieshim.json'}


def test_generator_rejects_empty_or_wrong_generation(tmp_path):
    header = tmp_path / 'empty.h'
    header.write_text('#define OTHER_CORE_MODULE_CORE_STATUS 0x32004\n')
    result = subprocess.run([sys.executable, str(ROOT / 'tools/gen_regdb_aiert.py'),
                             str(header), 'XAIEGBL', 'aie', str(tmp_path / 'out')],
                            capture_output=True, text=True)
    assert result.returncode != 0
    assert 'no register definitions' in result.stderr
    assert not (tmp_path / 'out').exists()


@pytest.mark.parametrize('stem', ['aie', 'aieml'])
def test_database_contains_no_masks_or_fields(stem):
    for path in data_dir(stem).glob('*.json'):
        data = json.loads(path.read_text())
        assert data['total_registers'] == sum(m['register_count'] for m in data['modules'])
        for module in data['modules']:
            registers = module['registers']
            assert module['register_count'] == len(registers)
            assert len({r['register_name'] for r in registers}) == len(registers)
            for r in registers:
                assert not r['register_name'].endswith(('_mask', '_lsb', '_width', '_defval'))
                assert 0 <= int(r['register_address'], 16) < 0x100000
