# 0x45424f VideoPaletteRangeSet
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45424f |
| Name | VideoPaletteRangeSet |
| Range | 0x45424f-0x454266 23 sha256:d9f4ccc03b4ec148e900dd51f37eb37f71fdb32310bc822902ec7d05afb4aa86 |
| System | 15 |
| File | 15_sound_video/0x45424f_VideoPaletteRangeSet.md |
| Status | written |
| Build order | 0 |
| Tracker | 1864 |
| Rules | UI U11 |
| Arguments | stdcall ret 8; first:u32@[ebp+8] (first palette entry a movie frame may change); count:u32@[ebp+0xc] (number of entries) |
| Returns | none |
| Reads | none |
| Writes | 0x4a7608:u32 movie palette first entry (80 in the file); 0x4a760c:u32 movie palette entry count (64 in the file) |
| Random | none |
| Calls | none |
| Called by | 0x43cb4e StartupIntroductionAndSettingsFileLoad; 0x454473 MovieVictoryOrDefeatPlay |
| Data | audio_video.json#tables.video_rules |
| Tests |  |

## What it does

Stores the range of palette entries that a movie's palette is copied into (0x45374c copies entries first to first + count - 1): 10 to 245 (10, 236) and 80 to 143 (80, 64) are the values its callers pass.

## How it is used

Called by the introduction movies 0x43cb4e (10, 236 before, 80, 64 after) and by the victory or defeat movie 0x454473 (the same pairs).

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x45424f-0x454250
u32[0x4a7608] = argument 1     # first palette entry a movie may change ; 0x454252-0x454255
u32[0x4a760c] = argument 2     # number of entries               ; 0x45425a-0x45425d
frame pop ebp; ret 8                                             ; 0x454262-0x454263
```
