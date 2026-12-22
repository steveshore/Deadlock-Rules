# 0x44e133 SoundDriverFunctionNotLoadedOneArgument
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44e133 |
| Name | SoundDriverFunctionNotLoadedOneArgument |
| Range | 0x44e133-0x44e13c 9 sha256:5985c8d6bbd0e4ce656c2805c9fbb493711ac09234bd06b17fc7dea2bc4aa9a9 |
| System | 15 |
| File | 15_sound_video/0x44e133_SoundDriverFunctionNotLoadedOneArgument.md |
| Status | written |
| Build order | 0 |
| Tracker | 2485 |
| Rules | UI U11.1 .159591 |
| Arguments | stdcall ret 0x4; argument 1:u32@[ebp+0x8] (not read) |
| Returns | i32@eax 0 |
| Reads | none |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | ptr@0x4a01ec; ptr@0x4a01f8; ptr@0x4a0204; ptr@0x4a0208; ptr@0x4a020c; ptr@0x4a022c; ptr@0x4a0230; ptr@0x4a0234; ptr@0x4a0238; ptr@0x4a023c; ptr@0x4a0240; ptr@0x4a0248; ptr@0x4a0250 |
| Data | none |
| Tests |  |

## What it does

Returns 0 and removes its 1 argument from the stack: the stand-in that the sound library pointer table 0x4a01e0 holds in the file for each WAIL32.DLL function of 1 argument until the sound library loader 0x44e1db fills the slot.

## How it is used

Held in the slots 0x4a01ec AIL_register_timer, 0x4a01f8 AIL_start_timer, 0x4a0204 _AIL_allocate_sample_handle, 0x4a0208 _AIL_sample_status, 0x4a020c _AIL_init_sample, 0x4a022c _AIL_start_sample, 0x4a0230 _AIL_stop_sample, 0x4a0234 _AIL_resume_sample, 0x4a0238 _AIL_end_sample, 0x4a023c _MEM_alloc_lock, 0x4a0240 _MEM_free_lock, 0x4a0248 _FILE_size and 0x4a0250 _AIL_sample_buffer_ready; with no sound library (WAIL32.DLL not loaded) every call through those slots reaches it, so nothing happens.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x44e133-0x44e134
return 0     # stands in for a WAIL32.DLL function of one argument until the sound library is loaded ; 0x44e136
frame pop ebp; ret 4     # removes the one argument              ; 0x44e138-0x44e139
```
