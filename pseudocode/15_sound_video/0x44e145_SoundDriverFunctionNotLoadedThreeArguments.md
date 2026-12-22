# 0x44e145 SoundDriverFunctionNotLoadedThreeArguments
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44e145 |
| Name | SoundDriverFunctionNotLoadedThreeArguments |
| Range | 0x44e145-0x44e14e 9 sha256:513465329d7c468911614c21e5cfb3f250efa66f029de456be295d5c9182f649 |
| System | 15 |
| File | 15_sound_video/0x44e145_SoundDriverFunctionNotLoadedThreeArguments.md |
| Status | written |
| Build order | 0 |
| Tracker | 1724 |
| Rules | UI U11.1 |
| Arguments | stdcall ret 0xc; argument 1:u32@[ebp+0x8] (not read); argument 2:u32@[ebp+0xc] (not read); argument 3:u32@[ebp+0x10] (not read) |
| Returns | i32@eax 0 |
| Reads | none |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | ptr@0x4a0210; ptr@0x4a0224; ptr@0x4a0228; ptr@0x4a025c |
| Data | none |
| Tests |  |

## What it does

Returns 0 and removes its 3 arguments from the stack: the stand-in that the sound library pointer table 0x4a01e0 holds in the file for each WAIL32.DLL function of 3 arguments until the sound library loader 0x44e1db fills the slot.

## How it is used

Held in the slots 0x4a0210 _AIL_set_sample_file, 0x4a0224 _AIL_set_sample_type, 0x4a0228 _AIL_set_sample_address and 0x4a025c (a 32nd slot that the loader 0x44e1db never fills: its 31 lookups end at 0x4a0258); with no sound library (WAIL32.DLL not loaded) every call through those slots reaches it, so nothing happens.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x44e145-0x44e146
return 0     # stands in for a WAIL32.DLL function of three arguments until the sound library is loaded ; 0x44e148
frame pop ebp; ret 0xc     # removes the three arguments         ; 0x44e14a-0x44e14b
```
