# 0x4380d8 SaveFileComputerPlayersBlockWrite
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4380d8 |
| Name | SaveFileComputerPlayersBlockWrite |
| Range | 0x4380d8-0x43817a 162 sha256:b9346da412d7d3548c2eba8b31cf4a2580c07d93d16e75177d3e9ebfb400379d |
| System | 16 |
| File | 16_files/0x4380d8_SaveFileComputerPlayersBlockWrite.md |
| Status | written |
| Build order | 1 |
| Tracker | 1202 |
| Rules | Appendix Save file layout |
| Arguments | stdcall ret 4; file:u32@[ebp+8] (handle of the open save file) |
| Returns | i32@eax 1 when the three pieces were written, 0 when a WriteFile call failed (the routine stops at the first failure) |
| Reads | 0x4b6904 task-force records, 7 players x 8 records of 0x84 bytes, record i of player p at 0x420 x p + 0x84 x i (the address is used as a number; 0x1ce0 bytes written); 0x4b5330 enemy masks, one 32-bit mask per player (the address is used as a number; 0x1c bytes written); 0x4b526c attack odds, 7 x 7 32-bit numbers at 28 x player + 4 x enemy (the address is used as a number; 0xc4 bytes written) |
| Writes | the save file (through WriteFile, 0x1ce0 + 0x1c + 0xc4 = 0x1dc0 bytes); task-force records through 0x41c0b8 (member check), 0x437ffe (destinations +0x10 to territory indexes) and 0x43806e (back to pointers, only when all three writes succeed); a local u32 bytes written (not checked) |
| Random | none |
| Calls | 0x41c0b8 ComputerTaskForceStaleMembersDrop; 0x437ffe TaskForceDestinationsToTerritoryIndexes; 0x465851; 0x43806e TaskForceDestinationsToPointers |
| Called by | 0x43846e SavedGameFileWrite |
| Data | none |
| Tests |  |

## What it does

Writes block 12 of the save file (Appendix .522741): checks every task force of the 7 players x 8 records (0x41c0b8), turns the destinations into territory indexes (0x437ffe), writes the task forces (0x1ce0 bytes from 0x4b6904), the enemy masks (0x1c bytes from 0x4b5330) and the attack odds (0xc4 bytes from 0x4b526c), then turns the destinations back into pointers (0x43806e). Returns 1, or 0 as soon as a WriteFile call returns 0.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx (room for bytes_written); push ebx; push esi; push edi ; 0x4380d8-0x4380de
ptr task_forces = 0x4b6904     # task-force records: 0x420 bytes per player, 8 records of 0x84 bytes each ; 0x4380df
i32 player = 0                                               ; 0x4380e4
while player < 7 (signed)     # tested at the end of each pass; the first pass always runs ; 0x438104-0x438108
{
    i32 force = 0                                            ; 0x4380e6
    while force < 8 (signed)     # tested at the end of each pass; the first pass always runs ; 0x4380fe-0x438102
    {
        call 0x41c0b8(task_forces + player * 0x420 + force * 0x84)     # task-force member check (stdcall ret 4); imul keeps the lower 32 bits ; 0x4380e8-0x4380f9
        force = force + 1                                    ; 0x4380fe
    }
    player = player + 1                                      ; 0x438104
}
TaskForceDestinationsToTerritoryIndexes 0x437ffe()          ; 0x43810a
i32 ok = WriteFile 0x465851(argument 1, task_forces, 0x1ce0, address of u32 bytes_written (local_0x4), 0)     # argument 1 = handle of the open save file; bytes_written is not checked ; 0x43810f-0x43811e
if ok == 0                                                   ; 0x438123-0x438125
{
    return 0     # the destinations stay territory indexes (0x43806e is not run) ; 0x438127-0x438129
}
ok = WriteFile 0x465851(argument 1, 0x4b5330, 0x1c, address of bytes_written, 0)     # 0x4b5330 enemy masks, one 32-bit mask per player ; 0x43812b-0x43813b
if ok == 0                                                   ; 0x438140-0x438142
{
    return 0     # the destinations stay territory indexes ; 0x438144-0x438146
}
ok = WriteFile 0x465851(argument 1, 0x4b526c, 0xc4, address of bytes_written, 0)     # 0x4b526c attack odds, 7 x 7 32-bit numbers at 28 x player + 4 x enemy ; 0x438148-0x43815b
if ok == 0                                                   ; 0x438160-0x438162
{
    return 0     # the destinations stay territory indexes ; 0x438164-0x438166
}
TaskForceDestinationsToPointers 0x43806e()                  ; 0x438168
return 1                                                     ; 0x43816d
frame pop edi; pop esi; pop ebx; pop ecx; pop ebp; ret 4     ; 0x438172-0x438177
```
