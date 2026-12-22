# 0x44e13c SoundDriverFunctionNotLoadedTwoArguments
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44e13c |
| Name | SoundDriverFunctionNotLoadedTwoArguments |
| Range | 0x44e13c-0x44e145 9 sha256:80064be18bc32c8a0393c7386d950a4ce9da5862fe37571b3b2c15323c244c22 |
| System | 15 |
| File | 15_sound_video/0x44e13c_SoundDriverFunctionNotLoadedTwoArguments.md |
| Status | written |
| Build order | 0 |
| Tracker | 1723 |
| Rules | UI U11.1 |
| Arguments | stdcall ret 0x8; argument 1:u32@[ebp+0x8] (not read); argument 2:u32@[ebp+0xc] (not read) |
| Returns | i32@eax 0 |
| Reads | none |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | ptr@0x4a01e8; ptr@0x4a01f0; ptr@0x4a01f4; ptr@0x4a0214; ptr@0x4a0218; ptr@0x4a021c; ptr@0x4a0220; ptr@0x4a0244 |
| Data | none |
| Tests |  |

## What it does

Returns 0 and removes its 2 arguments from the stack: the stand-in that the sound library pointer table 0x4a01e0 holds in the file for each WAIL32.DLL function of 2 arguments until the sound library loader 0x44e1db fills the slot.

## How it is used

Held in the slots 0x4a01e8 _AIL_set_preference, 0x4a01f0 AIL_set_timer_user, 0x4a01f4 AIL_set_timer_period, 0x4a0214 _AIL_set_sample_volume, 0x4a0218 _AIL_set_sample_pan, 0x4a021c _AIL_set_sample_loop_count, 0x4a0220 _AIL_set_sample_playback_rate and 0x4a0244 _FILE_read; with no sound library (WAIL32.DLL not loaded) every call through those slots reaches it, so nothing happens.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x44e13c-0x44e13d
return 0     # stands in for a WAIL32.DLL function of two arguments until the sound library is loaded ; 0x44e13f
frame pop ebp; ret 8     # removes the two arguments             ; 0x44e141-0x44e142
```
