# 0x41c110 ComputerTaskForceUnitAdd
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41c110 |
| Name | ComputerTaskForceUnitAdd |
| Range | 0x41c110-0x41c1f7 231 sha256:12cbdb4663561c70416d6ba9e031ac12b747b632b81c3bb5ef073c1371970114 |
| System | 12 |
| File | 12_computer_players/0x41c110_ComputerTaskForceUnitAdd.md |
| Status | written |
| Build order | 3 |
| Tracker | 637 |
| Rules | F33.15 |
| Arguments | stdcall ret 8; task_force:ptr@[ebp+8] (a task-force record in 0x4b6904, 0x84 bytes); unit:ptr@[ebp+0xc] (unit record) |
| Returns | none |
| Reads | 0x4b6904:task-force records, 7 players x 8 records of 0x84 bytes, record i of player p at 0x4b6904 + 0x420 x p + 0x84 x i (the address is used as a number); 0x476ef0:u32 class substitutes (11 classes x 4 32-bit values, d[0x476ef0 + 16 x wanted class + 4 x column]); task force + 0xa (i16 owner), + 0x24 + 2 x member slot (i16 member value: unit number, 0 empty, -k wants class k); unit + 0 (u16 unit number), + 0x7 (i8 class), + 0x36 (u16 task-force index + 1, 0 = none) |
| Writes | task force + 0x24 + 2 x member slot (i16 the unit's number) and + 0x44 + 4 x member slot (ptr the unit) for the slot taken; unit + 0x36 (u16 the task force's index + 1) |
| Random | none |
| Calls | 0x41c00e ComputerTaskForceMemberRemove |
| Called by | 0x41c2f8 ComputerTaskForceFill; 0x41d65e ComputerTaskForceBoardingUnitJoinOrDisband; 0x45020c ComputerTaskForceAttackPlatformsTakeOver |
| Data | computer_players.json#tables.class_substitutes |
| Tests |  |

## What it does

Adds a unit to a task force: first the first of its 16 slots wanting a class whose substitutes row (any of its 4 columns) holds the unit's class, else the first slot that is empty (member 16-bit value 0) or wants exactly the unit's class; with neither the unit is not added. A unit that is in a task force leaves it first (0x41c00e), then its number and pointer go into the slot and its task-force number becomes the slot index of the task force + 1.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx; push ebx; push esi; push edi ; 0x41c110-0x41c116
ptr unit = argument 2                                        ; 0x41c117
ptr task_force = argument 1                                  ; 0x41c11a
# pass 1: the first slot still wanting a class whose substitutes row holds the unit's class
i32 member_slot = 0                                          ; 0x41c11d
while member_slot < 0x10 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41c18d-0x41c190
    i32 wanted_class = 0 - sx16(i16[task_force + member_slot * 2 + 0x24])     # member 16-bit value: a negative 16-bit value -k wants class k ; 0x41c11f-0x41c126
    if wanted_class > 0 (signed)                             ; 0x41c129-0x41c12d
        i32 entry = 0                                        ; 0x41c12f
        while entry < 4 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41c187-0x41c18a
            if u32[0x476ef0 + (wanted_class << 4) + entry * 4] == sx8(i8[unit + 0x7])     # class substitutes row of the wanted class holds the unit's class ; 0x41c131-0x41c146
                if u16[unit + 0x36] != 0     # the unit is in a task force (this one or another) ; 0x41c148-0x41c14d
                    ComputerTaskForceMemberRemove 0x41c00e(unit)     # it leaves that one first ; 0x41c14f-0x41c150
                end
                u16[task_force + member_slot * 2 + 0x24] = u16[unit + 0]     # member 16-bit value = the unit's number ; 0x41c155-0x41c158
                u32[task_force + member_slot * 4 + 0x44] = unit     # member unit pointer ; 0x41c15d
                u16[unit + 0x36] = trunc16((task_force - (0x4b6904 + sx16(i16[task_force + 0xa]) * 0x420)) / 0x84 + 1)     # task-force number = slot index of the task force + 1; owner product signed, lower 32 bits kept; signed division, exact ; 0x41c161-0x41c180
                return     # jumps to the frame exit; eax holds no result ; 0x41c184
            end
            entry = entry + 1                                ; 0x41c186
        end
    end
    member_slot = member_slot + 1                            ; 0x41c18c
end
# pass 2: the first empty slot (16-bit value 0) or slot wanting exactly the unit's class
member_slot = 0                                              ; 0x41c192
while member_slot < 0x10 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41c1ea-0x41c1ed
    if u16[task_force + member_slot * 2 + 0x24] == 0 or sx16(i16[task_force + member_slot * 2 + 0x24]) == 0 - sx8(i8[unit + 0x7]) ; 0x41c194-0x41c1a9
        if u16[unit + 0x36] != 0                             ; 0x41c1ab-0x41c1b0
            ComputerTaskForceMemberRemove 0x41c00e(unit)     ; 0x41c1b2-0x41c1b3
        end
        u16[task_force + member_slot * 2 + 0x24] = u16[unit + 0]     ; 0x41c1b8-0x41c1bb
        u32[task_force + member_slot * 4 + 0x44] = unit      ; 0x41c1c0
        u16[unit + 0x36] = trunc16((task_force - (0x4b6904 + sx16(i16[task_force + 0xa]) * 0x420)) / 0x84 + 1)     # as in pass 1 ; 0x41c1c4-0x41c1e3
        return                                               ; 0x41c1e7
    end
    member_slot = member_slot + 1                            ; 0x41c1e9
end
# no slot: the unit is not added
frame pop edi; pop esi; pop ebx; pop ecx; pop ebp; ret 8     ; 0x41c1ef-0x41c1f4
```
