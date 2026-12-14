# Copyright (C) 2025-2026 Advanced Micro Devices, Inc. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0

"""Device model: geometry, tile layout, register naming, and the register JSON.

This is the bottom layer of the package — nothing here imports from the
transport, decode, or CLI layers.
"""

from aiedbg.device.regdata import data_dir, load_json

__all__ = ["data_dir", "load_json"]
