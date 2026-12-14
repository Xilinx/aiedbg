/*
 * Copyright (C) 2025-2026 Advanced Micro Devices, Inc. All Rights Reserved.
 * SPDX-License-Identifier: Apache-2.0
 */

// Stub. The tiling flow emits no XAie_Strm* calls into host.cc;
// routing.cc holds them all, and dma_channels are read from
// dfscheduleprovenancemap.json. build_view only needs the
// function to exist so it can slice code ranges.
void host_canonicalized() {}
