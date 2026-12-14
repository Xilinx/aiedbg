#!/usr/bin/env python3
# Copyright (C) 2025-2026 Advanced Micro Devices, Inc. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0

"""Compatibility shim — worker lives in the installed package."""

from aiedbg.transport.xsdb_py_worker import main

if __name__ == "__main__":
    raise SystemExit(main())
