# Copyright (C) 2025-2026 Advanced Micro Devices, Inc. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0

"""Turn raw register words into meaning.

Pure functions over integers plus the packaged register/event tables — no I/O,
no transport. Splitting this out is what lets the decoders be tested without a
board and reused by both the CLI and the debug UI.
"""
