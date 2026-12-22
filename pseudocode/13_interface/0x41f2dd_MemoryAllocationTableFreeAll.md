# 0x41f2dd MemoryAllocationTableFreeAll
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41f2dd |
| Name | MemoryAllocationTableFreeAll |
| Range | 0x41f2dd-0x41f309 44 sha256:48e3636d3d22726e42e12fa90d97a90bbdb29a5570235f2d364ce3e7172b9ed6 |
| System | 13 |
| File | 13_interface/0x41f2dd_MemoryAllocationTableFreeAll.md |
| Status | written |
| Build order | 3 |
| Tracker | 698;154 |
| Rules |  |
| Arguments | cdecl; none |
| Returns | none |
| Reads | 0x4b88f4:allocation table, 64 entries of 26 bytes (address used as a number); 0x4b8906:ptr entry + 0x12 block pointer |
| Writes | none (0x41f260 clears the entries and lowers the count) |
| Random | none |
| Calls | 0x41f260 MemoryAllocationTableFree |
| Called by | 0x440fac GameCloseAndResourcesFree; 0x441073 ProgramExitCleanUpAndQuit; 0x442dd1 MainRoutineAndTurnLoop |
| Data | none |
| Tests |  |

## What it does

Frees every block of the 64-entry allocation table 0x4b88f4 whose pointer is not 0, through 0x41f260.

## How it is used

Runs at start-up, when the table is still empty (0x442edb), when a game is closed (0x440fee) and at program exit (0x44116f).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi             ; 0x41f2dd-0x41f2e1
ptr table = 0x4b88f4     # the allocation table, 64 entries of 26 bytes, + 0x12 block pointer ; 0x41f2e2
i32 entry_index = 0                                          ; 0x41f2e7
while entry_index < 64 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41f300-0x41f303
    if u32[table + entry_index * 26 + 0x12] != 0             ; 0x41f2e9-0x41f2f1
        MemoryAllocationTableFree 0x41f260(u32[table + entry_index * 26 + 0x12])     # frees the block and clears the entry; the result is not read ; 0x41f2f3-0x41f2fa
    end
    entry_index = entry_index + 1                            ; 0x41f2ff
end
frame pop esi; pop ebx; pop ebp; ret                         ; 0x41f305-0x41f308
```
