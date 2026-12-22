# 0x4477d6 NetworkLibraryUnload
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4477d6 |
| Name | NetworkLibraryUnload |
| Range | 0x4477d6-0x4477f6 32 sha256:476cacbffc3df948c8377faf8cd29c9586ff8e9f9112571005686bbee5661812 |
| System | 13 |
| File | 13_interface/0x4477d6_NetworkLibraryUnload.md |
| Status | written |
| Build order | 0 |
| Tracker | 1581 |
| Rules | UI U1.5 |
| Arguments | cdecl; none |
| Returns | none |
| Reads | 0x5748d8:u32 network library module handle |
| Writes | 0x5748d8:u32 network library module handle (0) |
| Random | none |
| Calls | 0x46583f |
| Called by | 0x441073 ProgramExitCleanUpAndQuit |
| Data | none |
| Tests |  |

## What it does

Frees the network library that 0x447548 loaded, when it is loaded, and clears its handle.

## How it is used

Called at program exit.

## Pseudocode

```
frame push ebp; mov ebp, esp                                 ; 0x4477d6-0x4477d7
if u32[0x5748d8] network_library != 0                        ; 0x4477d9-0x4477e0
    FreeLibrary 0x46583f(u32[0x5748d8] network_library)      ; 0x4477e2-0x4477e8
    u32[0x5748d8] network_library = 0                        ; 0x4477ed-0x4477ef
end
frame pop ebp; ret                                           ; 0x4477f4-0x4477f5
```
