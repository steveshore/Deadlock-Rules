# 0x41cc48 ComputerTaskForceMembershipsRepair
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41cc48 |
| Name | ComputerTaskForceMembershipsRepair |
| Range | 0x41cc48-0x41cd5f 279 sha256:fb33341d64106723e5972f920fa308dd7998281609186fe3cc8e28bd458232f2 |
| System | 12 |
| File | 12_computer_players/0x41cc48_ComputerTaskForceMembershipsRepair.md |
| Status | written |
| Build order | 0 |
| Tracker | 645 |
| Rules | F33.15 |
| Arguments | stdcall ret 4; player:i32@[ebp+8] |
| Returns | none |
| Reads | 0x56545e-0x571d9e unit records (560 of 0x5c bytes): unit + 0 (u16 unit number), + 6 (u8 type, 0 = free record), + 8 (i8 owner), + 0x36 (i16 task force number + 1, 0 = none); 0x4b6904 task-force records (0x420 bytes per player, 8 records of 0x84 bytes): task force + 0 (u32 kind), + 0x24 + 2 x slot (i16 member value), + 0x44 + 4 x slot (ptr member unit); 0x476b30:u16 task-force templates (15 kinds x 16 32-bit values, lower 16 bits of each read); 0x571d9e:end of the unit records (the address is used as a number, the loop end) |
| Writes | task force + 0x44 + 4 x slot (ptr, set to 0) and + 0x24 + 2 x slot (i16, set to minus the template class) for each slot emptied; unit + 0x36 (u16, set to 0) |
| Random | none |
| Calls | none |
| Called by | 0x41bbb3 WarMinisterFollowUp |
| Data | computer_players.json#tables.task_force_templates |
| Tests |  |

## What it does

For each of the player's units in use, looks at the 16 slots of each of the player's 8 task forces for slots that hold the unit (member pointer is the unit, or member 16-bit value equals its unit number). The first such slot in the unit's own task force (+0x36 - 1) is kept; every other such slot is emptied (pointer 0, the slot wants its template class again); when no slot of its own task force holds it, the unit's +0x36 becomes 0. A unit in no task force is taken out of every slot that holds it.

## How it is used

Called once per turn by the War follow-up step 0x41bbb3 (upkeep, F33.15 .322256), before the stack limits 0x41c995 and 0x41d000.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx (room for one local); push ebx, esi, edi ; 0x41cc48-0x41cc4e
ptr unit = 0x56545e     # first unit record (560 records of 0x5c bytes) ; 0x41cc4f
while unit < 0x571d9e (unsigned)     # 0x571d9e: end of the unit records; the jump goes to the test at the foot first ; 0x41cc54, 0x41cd4b-0x41cd51
    if u8[unit + 6] != 0 and sx8(i8[unit + 8]) == argument 1     # a unit in use (type not 0) owned by the player ; 0x41cc59-0x41cc6a
        if u16[unit + 0x36] != 0     # the unit says it is in task force (+0x36) - 1 ; 0x41cc70-0x41cc75
            i32 found = 0     # local [ebp - 4]                  ; 0x41cc77-0x41cc79
            i32 index = 0                                        ; 0x41cc7c
            while index < 8 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41cce0-0x41cce4
                ptr task_force = argument 1 * 0x420 + index * 0x84 + 0x4b6904     # the player's task-force record number index; products keep their lower 32 bits ; 0x41cc7e-0x41cc8d
                i32 slot = 0                                     ; 0x41cc93
                while slot < 16 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41ccda-0x41ccde
                    # a slot holds the unit when its member pointer is the unit, or its member 16-bit value equals the unit number (+0)
                    if u32[task_force + 0x44 + slot * 4] == unit or sx16(i16[task_force + 0x24 + slot * 2]) == zx16(u16[unit + 0]) ; 0x41cc95-0x41cca5
                        if sx16(i16[unit + 0x36]) == index + 1 and found == 0     # the first slot in the unit's own task force ; 0x41cca7-0x41ccb6
                            found = found + 1     # it stays     ; 0x41ccb8-0x41ccbb
                        else
                            u32[task_force + 0x44 + slot * 4] = 0     # any other slot holding it is emptied ; 0x41ccbd-0x41ccbf
                            ptr template = (u32[task_force + 0] << 6) + 0x476b30     # the kind's template row of 16 32-bit values; the shift wraps ; 0x41ccc3-0x41ccc8
                            u16 wanted_class = trunc16(0 - u16[template + slot * 4])     # lower 16 bits of the slot's template 32-bit value, negated ; 0x41ccce-0x41ccd2
                            u16[task_force + 0x24 + slot * 2] = wanted_class     # the slot wants the template's class again ; 0x41ccd5
                        end
                    end
                    slot = slot + 1                              ; 0x41ccda
                end
                index = index + 1                                ; 0x41cce0
            end
            if found == 0, u16[unit + 0x36] = 0     # not found in its own task force: it is in none; then jumps to the next unit ; 0x41cce6-0x41ccf2
        else
            i32 index = 0     # the unit is in no task force        ; 0x41ccf4
            while index < 8 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41cd43-0x41cd46
                ptr task_force = argument 1 * 0x420 + index * 0x84 + 0x4b6904 ; 0x41ccf6-0x41cd05
                i32 slot = 0                                     ; 0x41cd0b
                while slot < 16 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41cd3d-0x41cd40
                    if u32[task_force + 0x44 + slot * 4] == unit or sx16(i16[task_force + 0x24 + slot * 2]) == zx16(u16[unit + 0]) ; 0x41cd0d-0x41cd1d
                        u32[task_force + 0x44 + slot * 4] = 0     # every slot holding it is emptied ; 0x41cd1f-0x41cd21
                        ptr template = (u32[task_force + 0] << 6) + 0x476b30     # the shift wraps ; 0x41cd25-0x41cd2a
                        u16 wanted_class = trunc16(0 - u16[template + slot * 4]) ; 0x41cd30-0x41cd34
                        u16[task_force + 0x24 + slot * 2] = wanted_class ; 0x41cd37
                    end
                    slot = slot + 1                              ; 0x41cd3c
                end
                index = index + 1                                ; 0x41cd42
            end
        end
    end
    unit = unit + 0x5c                                           ; 0x41cd48
end
frame pop edi, esi, ebx; pop ecx; pop ebp; ret 4                 ; 0x41cd57-0x41cd5c
```
