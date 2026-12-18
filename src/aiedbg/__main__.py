# Copyright (C) 2025-2026 Advanced Micro Devices, Inc. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0

"""Entry point for ``python -m aiedbg``; the implementation is aiedbg.cli.main."""

import sys

from aiedbg.cli.main import main

if __name__ == "__main__":
    sys.exit(main())
