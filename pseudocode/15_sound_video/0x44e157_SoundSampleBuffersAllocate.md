# 0x44e157 SoundSampleBuffersAllocate
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44e157 |
| Name | SoundSampleBuffersAllocate |
| Range | 0x44e157-0x44e1b2 91 sha256:2f00e51dd86ebd06545a0d9021c087a63138f2e9c52d51f25465570e3313b8fb |
| System | 15 |
| File | 15_sound_video/0x44e157_SoundSampleBuffersAllocate.md |
| Status | written |
| Build order | 0 |
| Tracker | 1726 |
| Rules | UI U11.1 |
| Arguments | cdecl, none |
| Returns | none |
| Reads | 0x57e0cc:u32 digital sound driver handle; 0x4a0258:ptr _AIL_minimum_sample_buffer_size; 0x4a023c:ptr _MEM_alloc_lock; 0x57e134:u32 sample buffer size in bytes |
| Writes | 0x57e134:u32 sample buffer size in bytes; 0x57e138:ptr sample buffer 0; 0x57e13c:ptr sample buffer 1; 0x57e144:ptr the third sample buffer |
| Random | none |
| Calls | indirect@0x44e16d; indirect@0x44e18a; indirect@0x44e197; indirect@0x44e1a4 |
| Called by | 0x44e1db SoundDriverLibraryLoadAndStart |
| Data | none |
| Tests |  |

## What it does

Asks the sound library for the smallest sample buffer of the digital driver at 11,025 Hz, format 0 (_AIL_minimum_sample_buffer_size), raises it to at least 16,384 bytes (a size of 16,384 or less, compared signed, becomes 16,384), keeps it in 0x57e134 and allocates three locked buffers of that size (_MEM_alloc_lock) into 0x57e138, 0x57e13c and 0x57e144.

## How it is used

Called by the sound library loader 0x44e1db (0x44e567) only after the digital driver opened (0x44eb29); the size is asked for 11,025 Hz even when the driver opened at 22,050 Hz.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                           ; 0x44e157-0x44e15a
ptr size_cell = 0x57e134     # sample buffer size in bytes       ; 0x44e15b
u32[size_cell] = call through u32[0x4a0258](u32[0x57e0cc], 0x2b11, 0)     # _AIL_minimum_sample_buffer_size(digital driver, 11,025 Hz, format 0) ; 0x44e160-0x44e173
if i32[size_cell] > 0x4000 (signed)                              ; 0x44e175-0x44e17b
    i32 size = i32[size_cell]                                    ; 0x44e17d-0x44e17f
else
    size = 0x4000     # at least 16,384 bytes                    ; 0x44e181
end
u32[size_cell] = size                                            ; 0x44e186
u32[0x57e138] = call through u32[0x4a023c](u32[size_cell])     # _MEM_alloc_lock(size): sample buffer 0 ; 0x44e188-0x44e190
u32[0x57e13c] = call through u32[0x4a023c](u32[size_cell])     # _MEM_alloc_lock(size): sample buffer 1 ; 0x44e195-0x44e19d
u32[0x57e144] = call through u32[0x4a023c](u32[size_cell])     # _MEM_alloc_lock(size): the third buffer ; 0x44e1a2-0x44e1aa
frame pop ebx; pop ebp; ret                                      ; 0x44e1af-0x44e1b1
```
