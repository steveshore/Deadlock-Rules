# 0x41c2f8 ComputerTaskForceFill
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41c2f8 |
| Name | ComputerTaskForceFill |
| Range | 0x41c2f8-0x41c4b0 440 sha256:a6069a5c5697a7a385f6fae460a8e8ee1fd0f92c82f0ce6ee1189449da02b9cb |
| System | 12 |
| File | 12_computer_players/0x41c2f8_ComputerTaskForceFill.md |
| Status | written |
| Build order | 4 |
| Tracker | 639 |
| Rules | F33.15 |
| Arguments | stdcall ret 4; task_force:ptr@[ebp+8] (a task-force record in 0x4b6904, 0x84 bytes) |
| Returns | none |
| Reads | 0x4b6904:task-force records, 7 players x 8 records of 0x84 bytes, record i of player p at 0x4b6904 + 0x420 x p + 0x84 x i (the address is used as a number); 0x476b30:u32 task-force templates (15 kinds x 16 32-bit values, d[0x476b30 + 64 x kind + 4 x member slot] = the class the slot wants, 0 = none); 0x4b8f84:u32 continent records + 0xc continents two steps away, not itself (bit per continent; record c at 0x4b8f78 + 0x14e x c); 0x47704c:text 'Bad unit class in FillTaskForce'; task force + 0 (u32 kind), + 0xa (i16 owner), + 0xe (i16 weight), + 0x10 (ptr destination territory, 0 = none), + 0x24 + 2 x member slot (i16 member value: unit number, 0 empty, -k wants class k); unit + 0 (u16 unit number), + 0x36 (u16 task-force index + 1, 0 = none), + 0x3c (ptr current territory); territory + 0x22 (i8 continent number) |
| Writes | task force + 0x24 + 2 x member slot (i16: the unit's number when one is taken, or minus the template class when an empty slot finds none) and + 0x44 + 4 x member slot (ptr member unit); unit + 0x36 (u16 task-force index + 1); a new Transport Units task force (made by 0x41cec4): + 0x24 (i16 -4, its first slot wants a Sea Transport), + 0x14 (i32 target continent), + 0x10 (ptr destination territory) |
| Random | none |
| Calls | 0x41c0b8 ComputerTaskForceStaleMembersDrop; 0x41c1f7 ComputerTaskForceFillCandidateUnitFind; 0x41d13c ComputerTaskForceTransportUnitsToJoinFind; 0x41c110 ComputerTaskForceUnitAdd; 0x41d1d3 ComputerTaskForceOfKindCount; 0x41cec4 ComputerTaskForceCreate; 0x41c00e ComputerTaskForceMemberRemove; 0x430287 DebugLogMessageWrite |
| Called by | 0x41cec4 ComputerTaskForceCreate; 0x41cfcb ComputerTaskForceFillAll |
| Data | computer_players.json#tables.task_force_templates |
| Tests |  |

## What it does

Fills a task force's member slots ('FillTaskForce'): after dropping members whose unit is gone (0x41c0b8), it runs 4 passes, each over the 16 slots, and for every empty or wanting slot asks 0x41c1f7 for a unit of the wanted class (pass 0) or of the class substitutes' column of that pass; a found unit leaves its old task force and takes the slot, except that for an Attack, Defend or Ghosts task force a unit on another continent two steps from the destination's continent goes instead to a Transport Units task force for that destination (an existing one from 0x41d13c, or a new one of weight one less while the player has fewer than 2). An empty slot for which nothing is found is set to want the template class, or gets a DEBUG.TXT line when that class is 11 or more.

## How it is used

Called for each new task force except Colonize Cont. and Transport Units (0x41cec4) and for every used slot of the player each turn (0x41cfcb).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8; push ebx; push esi; push edi ; 0x41c2f8-0x41c300
ptr task_force = argument 1                                  ; 0x41c301
ComputerTaskForceStaleMembersDrop 0x41c0b8(task_force)     # members whose unit died or changed owner: slot emptied, wants the template class again ; 0x41c304-0x41c305
i32 pass = 0     # [ebp-4]; the column of the class substitutes row ; 0x41c30a-0x41c30c
while pass < 4 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41c49a-0x41c4a1
    i32 member_slot = 0                                      ; 0x41c30f
    while member_slot < 0x10 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41c491-0x41c494
        i32 wanted_class = sx16(i16[task_force + member_slot * 2 + 0x24])     # member 16-bit value: unit number (above 0), 0 empty, -k wants class k ; 0x41c311
        if wanted_class > 0 (signed), go to next_slot     # the slot holds a unit ; 0x41c316-0x41c318
        if wanted_class == 0                                 ; 0x41c31e-0x41c320
            wanted_class = u32[0x476b30 + (u32[task_force + 0x0] kind << 6) + member_slot * 4]     # task-force template: the class this kind wants in this slot (0 = none) ; 0x41c322-0x41c32f
        else
            wanted_class = 0 - wanted_class                  ; 0x41c331
        end
        if wanted_class == 0, go to next_slot                ; 0x41c333-0x41c335
        ptr unit = ComputerTaskForceFillCandidateUnitFind 0x41c1f7(task_force, pass, wanted_class)     # [ebp-8] ; 0x41c33b-0x41c345
        if unit != 0                                         ; 0x41c348-0x41c34c
            ptr destination = u32[task_force + 0x10]     # destination territory, 0 = none ; 0x41c352-0x41c356, 0x41c35c
            if destination != 0 and u8[destination + 0x22] != u8[u32[unit + 0x3c] + 0x22] and ((1 << u8[u32[unit + 0x3c] + 0x22]) & u32[0x4b8f84 + sx8(i8[destination + 0x22]) * 0x14e]) != 0 and (u32[task_force + 0x0] == 3 or u32[task_force + 0x0] == 0xb or u32[task_force + 0x0] == 9)     # the unit's continent (its territory + 0x22) is not the destination's but is two steps from it (continent record + 0xc); kind Attack, Defend or Ghosts ; 0x41c35f-0x41c3a8
                ptr transport_task_force = ComputerTaskForceTransportUnitsToJoinFind 0x41d13c(sx16(i16[task_force + 0xa]) owner, destination) ; 0x41c3aa-0x41c3b7
                if transport_task_force != 0                 ; 0x41c3b9-0x41c3bb
                    ComputerTaskForceUnitAdd 0x41c110(transport_task_force, unit)     # ComputerTaskForceUnitAdd; this task force's slot stays as it was ; 0x41c3bd-0x41c3c1
                    go to next_slot                          ; 0x41c3c6
                end
                if ComputerTaskForceOfKindCount 0x41d1d3(sx16(i16[task_force + 0xa]), 5) >= 2 (signed), go to next_slot     # already 2 Transport Units task forces: the unit is left where it is ; 0x41c3cb-0x41c3da
                transport_task_force = ComputerTaskForceCreate 0x41cec4(sx16(i16[task_force + 0xa]), -1, -1, 0, 5, sx16(i16[task_force + 0xe]) - 1)     # ComputerTaskForceCreate: Transport Units, no region, enemy or destination, weight one less ; 0x41c3e0-0x41c3f8
                if transport_task_force == 0, go to next_slot     # no slot of low enough weight ; 0x41c3fa-0x41c3fc
                u16[transport_task_force + 0x24] = 0xfffc     # first member slot wants class 4, a Sea Transport ; 0x41c402
                u32[transport_task_force + 0x14] = sx8(i8[destination + 0x22])     # target continent ; 0x41c408-0x41c40f
                u32[transport_task_force + 0x10] = destination     ; 0x41c412-0x41c415
                ComputerTaskForceUnitAdd 0x41c110(transport_task_force, unit)     # ComputerTaskForceUnitAdd ; 0x41c418-0x41c41c
                go to next_slot                              ; 0x41c421
            end
            if u16[unit + 0x36] != 0     # the unit is in a task force: it leaves it first ; 0x41c423-0x41c42b
                ComputerTaskForceMemberRemove 0x41c00e(unit)     ; 0x41c42d-0x41c430
            end
            u16[task_force + member_slot * 2 + 0x24] = u16[unit + 0]     # member 16-bit value = the unit's number ; 0x41c435-0x41c43b
            u32[task_force + member_slot * 4 + 0x44] = unit     # member unit pointer ; 0x41c440-0x41c443
            u16[unit + 0x36] = trunc16((task_force - (0x4b6904 + sx16(i16[task_force + 0xa]) * 0x420)) / 0x84 + 1)     # task-force number = slot index + 1; owner product signed, lower 32 bits kept; signed division, exact ; 0x41c447-0x41c469
            go to next_slot                                  ; 0x41c46d
        end
        if u16[task_force + member_slot * 2 + 0x24] == 0     # an empty slot with no unit found: it now wants the template class ; 0x41c46f-0x41c475
            if wanted_class >= 0xb (signed)                  ; 0x41c477-0x41c47a
                DebugLogMessageWrite 0x430287(0x47704c)     # DEBUG.TXT line 'Bad unit class in FillTaskForce'; the slot stays empty ; 0x41c47c-0x41c486
            else
                u16[task_force + member_slot * 2 + 0x24] = trunc16(0 - wanted_class)     ; 0x41c488-0x41c48b
            end
        end
        next_slot: member_slot = member_slot + 1             ; 0x41c490
    end
    pass = pass + 1                                          ; 0x41c49a
end
frame pop edi; pop esi; pop ebx; pop ecx; pop ecx; pop ebp; ret 4 ; 0x41c4a7-0x41c4ad
```
