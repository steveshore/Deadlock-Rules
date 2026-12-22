# 0x437ffe TaskForceDestinationsToTerritoryIndexes
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x437ffe |
| Name | TaskForceDestinationsToTerritoryIndexes |
| Range | 0x437ffe-0x43806e 112 sha256:5d73f2f2187f2542815837deede6e1a6563ead4981d81bf35216bb5a0c5712c5 |
| System | 16 |
| File | 16_files/0x437ffe_TaskForceDestinationsToTerritoryIndexes.md |
| Status | written |
| Build order | 0 |
| Tracker | 1200 |
| Rules | Appendix Save file layout |
| Arguments | cdecl; none |
| Returns | none (eax is left from the last division or address step) |
| Reads | 0x4b6904 task-force records, 7 players x 8 records of 0x84 bytes, record i of player p at 0x420 x p + 0x84 x i (the address is used as a number): record + 0x10 (u32 destination, territory record pointer, 0 none); 0x4f241e territory records, 0x6ce bytes each (the address is used as a number) |
| Writes | 0x4b6904+0x10:u32 destination of each of the 56 task-force records, set to (pointer - 0x4f241e) / 0x6ce (signed, rounds toward zero) when it is not 0 |
| Random | none |
| Calls | none |
| Called by | 0x4380d8 SaveFileComputerPlayersBlockWrite |
| Data | none |
| Tests |  |

## What it does

Before the task forces are written (block 12, Appendix .522741), turns the destination pointer (+0x10) of every task-force record of the 7 players x 8 records into its territory index, (pointer - 0x4f241e) / 0x6ce with a signed division that rounds toward zero; a destination of 0 stays 0.

## How it is used

Called by the block 12 writer 0x4380d8 after its task-force check 0x41c0b8 and before the three WriteFile calls; TaskForceDestinationsToPointers 0x43806e turns the indexes back afterwards.

## Pseudocode

```
frame push ebx; push esi; push edi                           ; 0x437ffe-0x438000
ptr task_forces = 0x4b6904     # task-force records: 0x420 bytes per player, 8 records of 0x84 bytes each ; 0x438001
ptr territory_records = 0x4f241e     # territory records, 0x6ce bytes each ; 0x438006
i32 player = 0                                               ; 0x43800b
while player < 7 (signed)     # tested at the end of each pass; the first pass always runs ; 0x438065-0x438068
{
    i32 force = 0                                            ; 0x43800d
    while force < 8 (signed)     # tested at the end of each pass; the first pass always runs ; 0x43805f-0x438062
    {
        ptr destination_slot = task_forces + player * 0x420 + 0x10 + force * 0x84     # the record's destination (+0x10); written as (force << 5) + force = 33 32-bit values and player * 0x84 * 8; imul keeps the lower 32 bits ; 0x43800f-0x43801c
        if u32[destination_slot] != 0     # a destination of 0 stays 0 ; 0x438020-0x438024
        {
            # the address is worked out again in full before the read and before the write
            i32 offset = u32[destination_slot] - territory_records     ; 0x438026-0x43803a
            i32 territory_index = offset / 0x6ce     # cdq, idiv: signed, rounds toward zero; the remainder is not used; ecx is kept around it by push and pop ; 0x43803c-0x438045
            u32[destination_slot] = territory_index     # held on the stack while the address is worked out again ; 0x438046-0x43805c
        }
        force = force + 1                                    ; 0x43805e
    }
    player = player + 1                                      ; 0x438064
}
frame pop edi; pop esi; pop ebx; ret                         ; 0x43806a-0x43806d
```
