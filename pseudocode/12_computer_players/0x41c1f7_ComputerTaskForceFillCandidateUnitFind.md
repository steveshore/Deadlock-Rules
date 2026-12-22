# 0x41c1f7 ComputerTaskForceFillCandidateUnitFind
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41c1f7 |
| Name | ComputerTaskForceFillCandidateUnitFind |
| Range | 0x41c1f7-0x41c2f8 257 sha256:0f5a959908b46d8abc25a7eece0d7bfe7b5d4aca5dfde2492989cfa019434b33 |
| System | 12 |
| File | 12_computer_players/0x41c1f7_ComputerTaskForceFillCandidateUnitFind.md |
| Status | written |
| Build order | 2 |
| Tracker | 638 |
| Rules | F33.15 |
| Arguments | stdcall ret 0xc; task_force:ptr@[ebp+8] (task-force record in 0x4b6904, 0x84 bytes); pass:i32@[ebp+0xc] (0 to 3, the column of the class substitutes row); wanted_class:i32@[ebp+0x10] (the unit class the slot wants, 1 to 10) |
| Returns | ptr@eax the unit record found, or 0 when none qualifies or the substitutes row has no class for this pass |
| Reads | 0x476ef0:i32 class substitutes (11 classes x 4 32-bit values, d[0x476ef0 + 16 x class + 4 x pass]); 0x56545e:unit records, 560 of 0x5c bytes, to 0x571d9e (the addresses are used as numbers): unit + 0x7 (i8 class), + 0x8 (i8 owner), + 0x36 (i16 task-force index + 1, 0 = none), + 0x3c (ptr current territory); 0x4b6880:u32 task-force records minus one record (0x4b6904 - 0x84): the kind of the unit's own task force at 0x4b6880 + 0x420 x player + 0x84 x (unit + 0x36); 0x4b8f80:u32 continent records + 8 continents next to it (bit per continent; record c at 0x4b8f78 + 0x14e x c); task force + 0 (u32 kind), + 0xa (i16 player), + 0x10 (ptr destination territory, 0 = none), + 0x14 (i32 target continent); territory + 0x22 (u8 continent) |
| Writes | none |
| Random | none |
| Calls | 0x455cc5 SpyMissionAllowedForUnit |
| Called by | 0x41c2f8 ComputerTaskForceFill |
| Data | computer_players.json#tables.class_substitutes |
| Tests |  |

## What it does

Finds a unit for a task-force slot wanting a class: the class looked for is column pass of the class's substitutes row (0 = none: returns 0). Over the unit records in order, a unit of that class (or, for a slot wanting a Scout, any unit that may spy, 0x455cc5) of the task force's player qualifies when it is in no task force, or in a Reserve (kind 10) while the task force being filled is not a Reserve; a Sea Transport wanted by Colonize Cont. or Transport Units (kinds 4, 5) must stand on a continent next to the target continent (+0x14) and is taken at once; otherwise the first qualifying unit already on the destination's continent is returned, or with no destination the first qualifying unit, else the first qualifying unit found.

## How it is used

Called once per slot and pass by FillTaskForce 0x41c2f8 (passes 0 to 3, 16 slots each), with the class from the slot 16-bit value (minus the 16-bit value, or the template 32-bit value when the 16-bit value is 0).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8; push ebx; push esi; push edi ; 0x41c1f7-0x41c1ff
i32 wanted_class = argument 3     # the class the slot wants, 1 to 10 ; 0x41c200
ptr task_force = argument 1     # task-force record (0x84 bytes) ; 0x41c203
ptr first_elsewhere = 0     # the first qualifying unit not on the destination's continent ; 0x41c206-0x41c208
ptr substitutes_row = wanted_class << 4     # 4 32-bit values per class; wraps ; 0x41c20b-0x41c20d
substitutes_row = substitutes_row + 0x476ef0     # class substitutes ; 0x41c210
i32 pass = argument 2     # 0 to 3                              ; 0x41c215
i32 class_looked_for = i32[substitutes_row + pass * 4]     # 0 = no further substitute ; 0x41c218-0x41c21b
if class_looked_for != 0                                       ; 0x41c21e-0x41c222
    ptr unit = 0x56545e     # unit records, 560 of 0x5c bytes   ; 0x41c228
    go to walk_test     # the bound is tested before the first record ; 0x41c22d
    walk_next: if sx8(i8[unit + 0x7]) != class_looked_for     # the unit's class ; 0x41c232-0x41c239
        if wanted_class != 7, go to skip     # only a slot wanting a Scout takes another class ; 0x41c23b-0x41c23e
        if SpyMissionAllowedForUnit 0x455cc5(unit) == 0, go to skip     # a Scout slot takes any unit that may spy ; 0x41c244-0x41c24c
    end
    if sx8(i8[unit + 0x8]) != sx16(i16[task_force + 0xa]), go to skip     # not the task force's player ; 0x41c252-0x41c25c
    if u16[unit + 0x36] != 0     # the unit is in a task force  ; 0x41c25e-0x41c263
        if u32[task_force + 0] == 10, go to skip     # a Reserve takes no unit from any task force ; 0x41c265-0x41c268
        i32 unit_task_force_number = sx16(i16[unit + 0x36])     # task-force index + 1 ; 0x41c26a
        i32 record_dwords = unit_task_force_number             ; 0x41c26e
        unit_task_force_number = unit_task_force_number << 5     # wraps ; 0x41c270
        unit_task_force_number = unit_task_force_number + record_dwords     # x 33 32-bit values = x 0x84 bytes ; 0x41c273
        i32 player_offset = sx16(i16[task_force + 0xa])        ; 0x41c275
        player_offset = player_offset * 0x84     # signed multiply, lower 32 bits kept ; 0x41c279
        ptr player_records = player_offset * 8 + 0x4b6880     # 0x420 x player ; 0x41c27f
        # 0x4b6880 + 0x420 x player + 0x84 x (index + 1): the kind of the unit's own task force (record index of 0x4b6904)
        if u32[player_records + unit_task_force_number * 4] != 10, go to skip     # taken only from a Reserve ; 0x41c286-0x41c28a
    end
    if wanted_class == 4 and (u32[task_force + 0] == 4 or u32[task_force + 0] == 5)     # a Sea Transport for Colonize Cont. or Transport Units ; 0x41c28c-0x41c299
        ptr unit_territory = u32[unit + 0x3c]     # current territory ; 0x41c29b
        u8 unit_continent = u8[unit_territory + 0x22]          ; 0x41c29e
        u32 continent_bit = 1                                  ; 0x41c2a1
        continent_bit = continent_bit << unit_continent     # the shift uses the low 5 bits ; 0x41c2a6
        i32 target_record_words = i32[task_force + 0x14] * 0xa7     # target continent; signed multiply, lower 32 bits kept ; 0x41c2a8
        # continent record c at 0x4b8f78 + 0x14e x c; + 8 = the mask of continents next to it
        if continent_bit & u32[target_record_words * 2 + 0x4b8f80] == 0, go to skip ; 0x41c2af-0x41c2b6
        return unit     # taken at once, wherever the destination is ; 0x41c2b8-0x41c2ba
    end
    if u32[task_force + 0x10] == 0, return unit     # no destination: the first qualifying unit ; 0x41c2bc-0x41c2c0, 0x41c2d0-0x41c2d2
    ptr destination = u32[task_force + 0x10]                   ; 0x41c2c2
    u8 destination_continent = u8[destination + 0x22]          ; 0x41c2c5
    ptr current_territory = u32[unit + 0x3c]                   ; 0x41c2c8
    if destination_continent == u8[current_territory + 0x22], return unit     # already on the destination's continent ; 0x41c2cb-0x41c2ce, 0x41c2d0-0x41c2d2
    if first_elsewhere == 0, first_elsewhere = unit            ; 0x41c2d4-0x41c2da
    skip: unit = unit + 0x5c                                   ; 0x41c2dd
    walk_test: if unit < 0x571d9e (unsigned), go to walk_next     # end of the unit records ; 0x41c2e0-0x41c2e6
end
return first_elsewhere                                         ; 0x41c2ec
frame pop edi; pop esi; pop ebx; pop ecx; pop ecx; pop ebp; ret 0xc ; 0x41c2ef-0x41c2f5
```
