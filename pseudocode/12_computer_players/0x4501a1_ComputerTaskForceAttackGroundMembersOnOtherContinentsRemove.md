# 0x4501a1 ComputerTaskForceAttackGroundMembersOnOtherContinentsRemove
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4501a1 |
| Name | ComputerTaskForceAttackGroundMembersOnOtherContinentsRemove |
| Range | 0x4501a1-0x45020c 107 sha256:b5fc2f01d405ac0c634427bfe83b2c70508833bfff1a34d339a4d4c66ce9d009 |
| System | 12 |
| File | 12_computer_players/0x4501a1_ComputerTaskForceAttackGroundMembersOnOtherContinentsRemove.md |
| Status | written |
| Build order | 0 |
| Tracker | 1779 |
| Rules | F33.15 |
| Arguments | stdcall ret 4; task_force:ptr@[ebp+8] (task-force record, 0x84 bytes) |
| Returns | none |
| Reads | task_force + 0x10 (ptr destination territory), + 0x24 (16 i16 member values), + 0x44 (16 member pointers); unit + 6 (i8 type), + 0x3c (ptr territory), + 0x48 (ptr ship carrying it); 0x498551:i8 unit table byte 17 movement type (0x498540 + 24 x type; 1 ground); territory + 0x22 (u8 continent) of the unit's territory and of the destination |
| Writes | unit + 0x36 (u16 task force number + 1, set to 0); task_force + 0x44 + 4 x slot (member pointer, 0); task_force + 0x24 + 2 x slot (i16 member value, 0) |
| Random | none |
| Calls | none |
| Called by | 0x450d1b ComputerTaskForceAttackAndGhostsAction |
| Data | units.csv |
| Tests | T3-0x4501a1-01 |

## What it does

When the task force has a destination, every member unit that moves on the ground, is not carried by a ship and stands on another continent than the destination leaves the task force: its task-force number and its slot are cleared.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                           ; 0x4501a1-0x4501a4
ptr task_force = argument 1     # task-force record (0x84 bytes) ; 0x4501a5
i32 slot = 0                                                     ; 0x4501a8
while slot < 16 (signed)     # tested at the end of each pass; the first pass always runs ; 0x450202-0x450205
{
    if i16[task_force + 0x24 + slot * 2] > 0 (signed)     # member 16-bit value: a unit's number ; 0x4501aa-0x4501b0
        ptr unit = u32[task_force + 0x44 + slot * 4]     # member pointer ; 0x4501b2
        if sx8(i8[0x498551 + sx8(i8[unit + 6]) * 24]) == 1     # unit table byte 17 movement type of its type: ground ; 0x4501b6-0x4501c6
            if u32[task_force + 0x10] != 0     # the task force has a destination ; 0x4501c8-0x4501cc
                if u8[u32[unit + 0x3c] + 0x22] != u8[u32[task_force + 0x10] + 0x22]     # its territory's continent is not the destination's ; 0x4501ce-0x4501de
                    if u32[unit + 0x48] == 0     # not carried by a ship ; 0x4501e0-0x4501e8
                        u16[unit + 0x36] = 0     # the unit leaves the task force ; 0x4501ea-0x4501ee
                        u32[task_force + 0x44 + slot * 4] = 0     # member pointer cleared ; 0x4501f4-0x4501f6
                        u16[task_force + 0x24 + slot * 2] = 0     # the slot is empty ; 0x4501fa
                    end
                end
            end
        end
    end
    slot = slot + 1                                              ; 0x450201
}
frame pop ebx; pop ebp; ret 4                                    ; 0x450207-0x450209
```
