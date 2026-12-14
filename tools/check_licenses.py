#!/usr/bin/env python3
# Copyright (C) 2025-2026 Advanced Micro Devices, Inc. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0

"""Check license coverage of repository files, including pending additions.

Text files carry a notice in their first 8 KiB. Formats that cannot carry
comments use an adjacent .license file. Symlink aliases inherit the target's
notice. Run from any directory inside the checkout; no third-party tools needed.
"""

import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
IDENTIFIER = re.compile(r'SPDX-License-Identifier:\s*([A-Za-z0-9.-]+)')


def check_file(path):
    if path.is_symlink():
        target = path.resolve()
        try:
            target.relative_to(ROOT)
        except ValueError:
            return 'symlink target is outside this repository'
        if not target.is_file():
            return 'symlink target is missing or outside this repository'
        path = target
    sidecar = Path(str(path) + '.license')
    notice = sidecar if sidecar.is_file() else path
    try:
        with notice.open(encoding='utf-8') as f:
            text = f.read(8192)
    except UnicodeDecodeError:
        return 'binary file requires an adjacent .license notice'
    match = IDENTIFIER.search(text)
    if not match:
        return 'missing SPDX license identifier'
    if match.group(1) not in ('Apache-2.0', 'MIT'):
        return 'unexpected license identifier: ' + match.group(1)
    if not re.search(r'copyright', text, re.I):
        return 'missing copyright attribution'
    if path.suffix == '.json' and notice == path:
        return 'JSON requires an adjacent .license notice'
    return None


def main():
    tracked = subprocess.check_output(
        ['git', 'ls-files', '--cached', '--others', '--exclude-standard', '-z'],
        cwd=ROOT).decode().split('\0')
    files = sorted(set(name for name in tracked if name and
                       ((ROOT / name).exists() or (ROOT / name).is_symlink())))
    errors = []
    for name in files:
        issue = check_file(ROOT / name)
        if issue:
            errors.append(f'{name}: {issue}')
    if errors:
        print('\n'.join(errors))
        return 1
    print(f'OK: license and copyright notices cover all {len(files)} files.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
