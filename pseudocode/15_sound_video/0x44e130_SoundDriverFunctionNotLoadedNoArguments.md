# 0x44e130 SoundDriverFunctionNotLoadedNoArguments
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44e130 |
| Name | SoundDriverFunctionNotLoadedNoArguments |
| Range | 0x44e130-0x44e133 3 sha256:4bc724f3b1d0caf4fe369c18cba3102e6c4ea057f63fe1587e3973134a7f755e |
| System | 15 |
| File | 15_sound_video/0x44e130_SoundDriverFunctionNotLoadedNoArguments.md |
| Status | written |
| Build order | 0 |
| Tracker | 2484 |
| Rules | UI U11.1 .159591 |
| Arguments | cdecl, none |
| Returns | i32@eax 0 |
| Reads | none |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | ptr@0x4a01e0; ptr@0x4a01e4; ptr@0x4a0200; ptr@0x4a024c; ptr@0x4a0258 |
| Data | none |
| Tests |  |

## What it does

Returns 0 and removes no arguments from the stack: the stand-in that the sound library pointer table 0x4a01e0 holds in the file for each WAIL32.DLL function of 0 arguments until the sound library loader 0x44e1db fills the slot.

## How it is used

Held in the slots 0x4a01e0 _AIL_startup, 0x4a01e4 _AIL_shutdown, 0x4a0200 _AIL_last_error, 0x4a024c _AIL_serve and 0x4a0258 _AIL_minimum_sample_buffer_size; with no sound library (WAIL32.DLL not loaded) every call through those slots reaches it, so nothing happens.

## Pseudocode

```
return 0     # stands in for a WAIL32.DLL function of no arguments until the sound library is loaded ; 0x44e130
frame ret     # removes no arguments                             ; 0x44e132
```
