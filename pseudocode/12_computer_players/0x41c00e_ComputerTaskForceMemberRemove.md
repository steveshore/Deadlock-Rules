# 0x41c00e ComputerTaskForceMemberRemove
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41c00e |
| Name | ComputerTaskForceMemberRemove |
| Range | 0x41c00e-0x41c0b8 170 sha256:411491096ec632cfa960569b96cadf0b60b583e1b18758c4ad26db1734e61730 |
| System | 12 |
| File | 12_computer_players/0x41c00e_ComputerTaskForceMemberRemove.md |
| Status | written |
| Build order | 2 |
| Tracker | 635 |
| Rules | F12.2 + F33.15 |
| Arguments | stdcall ret 4; unit:ptr@[ebp+8] (unit record) |
| Returns | none |
| Reads | unit + 0x6 (i8 unit type, 12 = Sea Transport), + 0x8 (i8 owner), + 0x36 (i16 task-force index + 1, 0 = none), + 0x48 + 4 x cargo slot (ptr carried unit, 3 slots, read for a Sea Transport only); 0x4b6880:task-force records minus one record (0x4b6904 - 0x84; the address is used as a number: 0x4b6880 + 0x420 x owner + 0x84 x (unit + 0x36) is the unit's task force): task force + 0 (u32 kind), + 0x44 + 4 x slot (ptr member unit, 16 slots, and + 0x84 once at slot 16 when the unit is in no slot); 0x476b30:u16 task-force templates (15 kinds x 16 32-bit values, lower 16 bits of each read) |
| Writes | task force + 0x44 + 4 x slot (ptr, set to 0) and + 0x24 + 2 x slot (i16, set to minus the template class) for the unit's slot; unit + 0x36 (u16, set to 0); the same for each unit a Sea Transport carries (recursive calls) |
| Random | none |
| Calls | 0x430287 DebugLogMessageWrite; 0x41c00e ComputerTaskForceMemberRemove |
| Called by | 0x41b903 WarMinisterIdleSeaTransportsDisband; 0x41c00e ComputerTaskForceMemberRemove; 0x41c110 ComputerTaskForceUnitAdd; 0x41c2f8 ComputerTaskForceFill; 0x41c6c3 WarMinisterStackLimitWeakerUnitDisband; 0x41d65e ComputerTaskForceBoardingUnitJoinOrDisband; 0x41da1e ComputerTaskForceColonizeContinentAndTransportUnitsAction; 0x41eaf4 ComputerTaskForceOwnSeasAction; 0x4506ff ComputerTaskForceAttackTargetChoose |
| Data | computer_players.json#tables.task_force_templates |
| Tests | T3-0x41c00e-01 |

## What it does

Takes a unit out of its computer task force (unit + 0x36, index + 1): its member slot loses the pointer and wants the template's class again (minus the lower 16 bits of template 0x476b30 + 64 x kind + 4 x slot), and unit + 0x36 becomes 0; a unit not found in any of the 16 slots only gets a DEBUG.TXT line (0x430287 'Couldn't remove army from task force in RemoveArmyFromTaskForce') and keeps its + 0x36. When the unit is a Sea Transport (type 12), each unit it carries (cargo slots + 0x48, + 0x4c, + 0x50) is taken out of its own task force the same way.

## How it is used

Called before a unit joins another task force (0x41c110), when a task force drops members (for example Colonize Cont. and Transport Units 0x41da1e, the OwnSeas trims in 0x41eaf4, the Attack target retry in 0x4506ff), before a computer unit is disbanded (0x41b903, 0x41c6c3, 0x41d65e), and by itself for a transport's cargo.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi       ; 0x41c00e-0x41c012
ptr unit = argument 1     # the unit record to take out of its task force ; 0x41c013
if u16[unit + 0x36] == 0, go to done     # in no task force: nothing to do ; 0x41c016-0x41c01b
i32 owner = sx8(i8[unit + 0x8])                                ; 0x41c021
ptr task_force = owner * 0x420     # signed multiply, lower 32 bits kept ; 0x41c025
i32 task_force_number = sx16(i16[unit + 0x36])     # task-force index + 1 ; 0x41c02b
i32 record_offset = task_force_number * 0x84     # signed multiply, lower 32 bits kept ; 0x41c02f
task_force = task_force + record_offset                        ; 0x41c035
task_force = task_force + 0x4b6880     # 0x4b6880 + 0x84 x (index + 1) = record index of the task-force records 0x4b6904 ; 0x41c037
i32 slot = 0                                                   ; 0x41c03d
go to search_test     # the first test comes before any increment ; 0x41c03f
search_next: slot = slot + 1                                   ; 0x41c041
# at slot 16 this reads + 0x84, the next record's kind 32-bit value, before the bound test ends the search
search_test: if unit == u32[task_force + 0x44 + slot * 4], go to search_end     # the slot's member pointer ; 0x41c042-0x41c046
if slot < 16 (signed), go to search_next                       ; 0x41c048-0x41c04b
search_end: if slot >= 16 (signed)     # the unit is in none of the 16 slots ; 0x41c04d-0x41c050
    DebugLogMessageWrite 0x430287(0x47700c)     # debug line "Couldn't remove army from task force in RemoveArmyFromTaskForce"; unit + 0x36 is left as it is ; 0x41c052-0x41c057
    go to done                                                 ; 0x41c05c
end
u32 zero = 0                                                   ; 0x41c05e
u32[task_force + 0x44 + slot * 4] = zero     # the slot loses its member ; 0x41c060
ptr template = u32[task_force + 0]     # the task force's kind  ; 0x41c064
template = template << 6     # 16 32-bit values per kind; wraps       ; 0x41c066
template = template + 0x476b30     # task-force templates      ; 0x41c069
u16 wanted_class = u16[template + slot * 4]     # lower 16 bits of the slot's template 32-bit value ; 0x41c06f
wanted_class = trunc16(0 - wanted_class)                       ; 0x41c073
u16[task_force + 0x24 + slot * 2] = wanted_class     # the slot wants the template's class again (negative 16-bit value) ; 0x41c076
u16[unit + 0x36] = 0     # the unit is in no task force        ; 0x41c07b
i32 unit_type = sx8(i8[unit + 0x6])                            ; 0x41c081
if unit_type == 12     # Sea Transport: its cargo leaves its task forces too ; 0x41c085-0x41c088
    i32 cargo_slot = 0                                         ; 0x41c08a
    while cargo_slot < 3 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41c0ad-0x41c0b0
        if u32[unit + 0x48 + cargo_slot * 4] != 0     # cargo pointer of this slot ; 0x41c08c-0x41c091
            ComputerTaskForceMemberRemove 0x41c00e(u32[unit + 0x48 + cargo_slot * 4])     # recursive; then jumps over the else part ; 0x41c093-0x41c09c
        else
            if u32[unit + 0x48] != 0     # reads cargo slot 0, not this slot ; 0x41c09e-0x41c0a2
                ComputerTaskForceMemberRemove 0x41c00e(u32[unit + 0x48])     # cargo slot 0 again: returns at once when its + 0x36 is already 0 ; 0x41c0a4-0x41c0a7
            end
        end
        cargo_slot = cargo_slot + 1                            ; 0x41c0ac
    end
end
done: frame pop esi; pop ebx; pop ebp; ret 4                   ; 0x41c0b2-0x41c0b5
```
