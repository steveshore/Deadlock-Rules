# 0x41c0b8 ComputerTaskForceStaleMembersDrop
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41c0b8 |
| Name | ComputerTaskForceStaleMembersDrop |
| Range | 0x41c0b8-0x41c110 88 sha256:d64e68213bd1d8cf523ec6a803f5788e4e337f9dd612a195606b4a434e3fbb64 |
| System | 12 |
| File | 12_computer_players/0x41c0b8_ComputerTaskForceStaleMembersDrop.md |
| Status | written |
| Build order | 0 |
| Tracker | 636 |
| Rules | F33.15 |
| Arguments | stdcall ret 4; task_force:ptr@[ebp+8] (a task-force record in 0x4b6904, 0x84 bytes) |
| Returns | none |
| Reads | task force + 0 (u32 kind), + 0xa (i16 player), + 0x24 + 2 x slot (i16 member value: the unit number, or minus a wanted class), + 0x44 + 4 x slot (ptr member unit, 16 slots); unit + 0 (u16 unit number), + 8 (i8 owner); 0x476b30:u16 task-force templates (15 kinds x 16 32-bit values, lower 16 bits of each read) |
| Writes | task force + 0x44 + 4 x slot (ptr, set to 0) and + 0x24 + 2 x slot (i16, set to minus the template class) for each member dropped |
| Random | none |
| Calls | none |
| Called by | 0x41c2f8 ComputerTaskForceFill; 0x41ef29 ComputerTaskForceActionStep; 0x4380d8 SaveFileComputerPlayersBlockWrite |
| Data | computer_players.json#tables.task_force_templates |
| Tests |  |

## What it does

For each of the task force's 16 slots that has a member pointer, drops the member when the record's unit number (+0, read unsigned) no longer equals the slot's member 16-bit value (read signed, so a unit numbered 0x8000 or more is always dropped) or the unit's owner (+8) is not the task force's player (+0xa): the pointer becomes 0 and the slot wants its template class again (the negated lower 16 bits of template 0x476b30 + 64 x kind + 4 x slot).

## How it is used

Run on a task force before it is filled (FillTaskForce 0x41c2f8), before each task-force handler (0x41ef29), and on every record (7 players x 8) when the game is saved (SaveFileComputerPlayersBlockWrite 0x4380d8), so saving also drops such members.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                           ; 0x41c0b8-0x41c0bb
ptr task_force = argument 1     # task-force record (0x84 bytes) ; 0x41c0bc
i32 slot = 0                                                     ; 0x41c0bf
while slot < 16 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41c106-0x41c109
    if u32[task_force + 0x44 + slot * 4] != 0     # the slot's member unit pointer ; 0x41c0c1-0x41c0c6
        ptr member = u32[task_force + 0x44 + slot * 4]           ; 0x41c0c8
        i32 member_number = zx16(u16[member + 0])     # the unit number the record holds now ; 0x41c0cc
        i32 slot_word = sx16(i16[task_force + 0x24 + slot * 2])     # the slot's member 16-bit value: the unit number it was given ; 0x41c0cf
        # the second test reads the pointer again: the unit's owner against the task force's player
        if member_number != slot_word or sx8(i8[u32[task_force + 0x44 + slot * 4] + 8]) != sx16(i16[task_force + 0xa]) ; 0x41c0d4-0x41c0e6
            i32 zero = 0                                         ; 0x41c0e8
            u32[task_force + 0x44 + slot * 4] = zero     # drop the member ; 0x41c0ea
            ptr template = (u32[task_force + 0] << 6) + 0x476b30     # the kind's template row of 16 32-bit values; the shift wraps ; 0x41c0ee-0x41c0f3
            u16 wanted_class = u16[template + slot * 4]     # lower 16 bits of the slot's template 32-bit value ; 0x41c0f9
            wanted_class = trunc16(0 - wanted_class)             ; 0x41c0fd
            u16[task_force + 0x24 + slot * 2] = wanted_class     # the slot wants the template's class again (negative 16-bit value) ; 0x41c100
        end
    end
    slot = slot + 1                                              ; 0x41c105
end
frame pop ebx; pop ebp; ret 4                                    ; 0x41c10b-0x41c10d
```
