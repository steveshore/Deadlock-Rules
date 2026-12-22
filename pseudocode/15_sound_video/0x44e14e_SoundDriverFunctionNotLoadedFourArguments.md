# 0x44e14e SoundDriverFunctionNotLoadedFourArguments
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44e14e |
| Name | SoundDriverFunctionNotLoadedFourArguments |
| Range | 0x44e14e-0x44e157 9 sha256:d430db53b8380eaf19d3f726a19368c60513da43412204111246aca3cc6b6013 |
| System | 15 |
| File | 15_sound_video/0x44e14e_SoundDriverFunctionNotLoadedFourArguments.md |
| Status | written |
| Build order | 0 |
| Tracker | 1725 |
| Rules | UI U11.1 |
| Arguments | stdcall ret 0x10; argument 1:u32@[ebp+0x8] (not read); argument 2:u32@[ebp+0xc] (not read); argument 3:u32@[ebp+0x10] (not read); argument 4:u32@[ebp+0x14] (not read) |
| Returns | i32@eax 0 |
| Reads | none |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | ptr@0x4a01fc; ptr@0x4a0254 |
| Data | none |
| Tests |  |

## What it does

Returns 0 and removes its 4 arguments from the stack: the stand-in that the sound library pointer table 0x4a01e0 holds in the file for each WAIL32.DLL function of 4 arguments until the sound library loader 0x44e1db fills the slot.

## How it is used

Held in the slots 0x4a01fc _AIL_waveOutOpen and 0x4a0254 _AIL_load_sample_buffer; with no sound library (WAIL32.DLL not loaded) every call through those slots reaches it, so nothing happens.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x44e14e-0x44e14f
return 0     # stands in for a WAIL32.DLL function of four arguments until the sound library is loaded ; 0x44e151
frame pop ebp; ret 0x10     # removes the four arguments         ; 0x44e153-0x44e154
```
