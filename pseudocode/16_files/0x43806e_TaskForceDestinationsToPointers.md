# 0x43806e TaskForceDestinationsToPointers
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43806e |
| Name | TaskForceDestinationsToPointers |
| Range | 0x43806e-0x4380d8 106 sha256:29b0cd4fb66ca1e1ae61b186fc29769bd5d39363db103157c46241f6b8d1336a |
| System | 16 |
| File | 16_files/0x43806e_TaskForceDestinationsToPointers.md |
| Status | written |
| Build order | 0 |
| Tracker | 1201 |
| Rules | Appendix Save file layout |
| Arguments | cdecl; none |
| Returns | none (eax is left as 8, the record counter at the end) |
| Reads | 0x4b6904 task-force records, 7 players x 8 records of 0x84 bytes, record i of player p at 0x420 x p + 0x84 x i (the address is used as a number): record + 0x10 (i32 destination territory index, 0 none); 0x4f241e territory records, 0x6ce bytes each (the address is used as a number) |
| Writes | 0x4b6904+0x10:u32 destination of each of the 56 task-force records, set to 0x4f241e + index x 0x6ce (imul, lower 32 bits kept) when the index is not 0 |
| Random | none |
| Calls | none |
| Called by | 0x4380d8 SaveFileComputerPlayersBlockWrite; 0x43817a SaveFileComputerPlayersBlockRead |
| Data | none |
| Tests |  |

## What it does

Turns the destination territory index (+0x10) of every task-force record of the 7 players x 8 records back into a territory record pointer, 0x4f241e + index x 0x6ce; an index of 0 stays 0. The index is not checked against the territory count.

## How it is used

Called by the block 12 writer 0x4380d8 after its three WriteFile calls (undoing TaskForceDestinationsToTerritoryIndexes 0x437ffe) and by the block 12 reader 0x43817a after the task forces are read.

## Pseudocode

```
frame push ebx; push esi; push edi                           ; 0x43806e-0x438070
ptr task_forces = 0x4b6904     # task-force records: 0x420 bytes per player, 8 records of 0x84 bytes each ; 0x438071
ptr territory_records = 0x4f241e     # territory records, 0x6ce bytes each ; 0x438076
i32 player = 0                                               ; 0x43807b
while player < 7 (signed)     # tested at the end of each pass; the first pass always runs ; 0x4380cf-0x4380d2
{
    i32 force = 0                                            ; 0x43807d
    while force < 8 (signed)     # tested at the end of each pass; the first pass always runs ; 0x4380c9-0x4380cc
    {
        ptr destination_slot = task_forces + player * 0x420 + 0x10 + force * 0x84     # the record's destination (+0x10); written as (force << 5) + force = 33 32-bit values and player * 0x84 * 8; imul keeps the lower 32 bits ; 0x43807f-0x43808c
        if u32[destination_slot] != 0     # an index of 0 stays 0 (no pointer to territory record 0 is made) ; 0x438090-0x438094
        {
            # the address is worked out again in full before the read and before the write
            ptr territory = i32[destination_slot] * 0x6ce + territory_records     # imul keeps the lower 32 bits ; 0x438096-0x4380ae
            u32[destination_slot] = territory     # held on the stack while the address is worked out again ; 0x4380b0-0x4380c6
        }
        force = force + 1                                    ; 0x4380c8
    }
    player = player + 1                                      ; 0x4380ce
}
frame pop edi; pop esi; pop ebx; ret                         ; 0x4380d4-0x4380d7
```
