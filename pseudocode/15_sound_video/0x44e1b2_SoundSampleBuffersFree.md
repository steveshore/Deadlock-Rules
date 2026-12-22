# 0x44e1b2 SoundSampleBuffersFree
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44e1b2 |
| Name | SoundSampleBuffersFree |
| Range | 0x44e1b2-0x44e1db 41 sha256:fb173c8d9337667a2b9710c1b2889304b369558d5bef2835b79cf9ad3d3da8bb |
| System | 15 |
| File | 15_sound_video/0x44e1b2_SoundSampleBuffersFree.md |
| Status | written |
| Build order | 0 |
| Tracker | 1727 |
| Rules | UI U11.1 |
| Arguments | cdecl, none |
| Returns | none |
| Reads | 0x4a0240:ptr _MEM_free_lock; 0x57e138:ptr sample buffer 0; 0x57e13c:ptr sample buffer 1; 0x57e144:ptr the third sample buffer |
| Writes | none |
| Random | none |
| Calls | indirect@0x44e1bb; indirect@0x44e1c7; indirect@0x44e1d3 |
| Called by | 0x44e5d3 SoundDriverLibraryStopAndUnload |
| Data | none |
| Tests |  |

## What it does

Frees the three sample buffers 0x57e138, 0x57e13c and 0x57e144 through the sound library's _MEM_free_lock; the cells are not cleared.

## How it is used

Called by the sound shut-down 0x44e5d3 (0x44e5e5) after _AIL_shutdown, before WAIL32.DLL is freed.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x44e1b2-0x44e1b3
call through u32[0x4a0240](u32[0x57e138])     # _MEM_free_lock(sample buffer 0) ; 0x44e1b5-0x44e1bb
call through u32[0x4a0240](u32[0x57e13c])     # _MEM_free_lock(sample buffer 1) ; 0x44e1c1-0x44e1c7
call through u32[0x4a0240](u32[0x57e144])     # _MEM_free_lock(the third buffer) ; 0x44e1cd-0x44e1d3
frame pop ebp; ret                                               ; 0x44e1d9-0x44e1da
```
