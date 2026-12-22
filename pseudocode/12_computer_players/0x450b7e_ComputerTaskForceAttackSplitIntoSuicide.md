# 0x450b7e ComputerTaskForceAttackSplitIntoSuicide
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x450b7e |
| Name | ComputerTaskForceAttackSplitIntoSuicide |
| Range | 0x450b7e-0x450ccc 334 sha256:3f0460edab266c91dd95d19e989feb92971549cb532eeb9eabb4a84b10724bdd |
| System | 12 |
| File | 12_computer_players/0x450b7e_ComputerTaskForceAttackSplitIntoSuicide.md |
| Status | written |
| Build order | 5 |
| Tracker | 1791 |
| Rules | F33.15 |
| Arguments | stdcall ret 4; task_force:ptr@[ebp+8] (Attack or Ghosts task force record, 0x84 bytes) |
| Returns | i32@eax 1 when it split, else 0 |
| Reads | task_force + 0 (u32 kind), + 0x8 (i16 enemy), + 0xa (i16 player), + 0xc (i16 region), + 0xe (i16 weight), + 0x10 (ptr destination), + 0x20 (u32 split countdown), + 0x24 (16 i16 member values), + 0x44 (16 member pointers); each new task force's + 0x44 (16 member pointers); 0x476b30:u32 task-force templates (16 class numbers per kind, lower 16 bits read); 0x4b6904: task-force records (0x420 bytes per player, 0x84 per task force) as the base of the task-force number |
| Writes | task_force + 0x20 (u32 split countdown), + 0x24 (i16 member values: template class wanted again, negated), + 0x44 (member pointers: 0); new task forces + 0x24, + 0x44 (moved members), + 0x14 (u32 Suicide countdown: 0 the first, 1 the second); unit + 0x36 (u16 task-force number + 1) of each moved member |
| Random | first generator x1 @0x450b90 |
| Calls | 0x440696 FirstGeneratorNext; 0x41cec4 ComputerTaskForceCreate; 0x41cf43 ComputerTaskForceEnd |
| Called by | 0x450d1b ComputerTaskForceAttackAndGhostsAction |
| Data | computer_players.json#tables.task_force_templates |
| Tests | T3-0x450b7e-01 |

## What it does

Counts down the split: when + 0x20 is 0 it sets it to 3 + (draw & 7), 3 to 10, and returns 0; otherwise it lowers it by 1 and at 0 makes two Suicide task forces (0x41cec4 kind 14) with the same player, region, enemy, destination and weight. If either was not made, the one made ends and 0 is returned; else every member moves, odd slots to the first and even slots to the second, into the first slot with no unit pointer, its old slot wanting its template class again; the first Suicide countdown (+ 0x14) is 0 and the second 1, and it returns 1.

## How it is used

Called by Attack and Ghosts 0x450d1b with 8+ slots in use (6+ with one colony territory, 4+ once the countdown runs). Draw order: one first-generator number at 0x450b90, only on the call that starts the countdown; the callees 0x41cec4 (with its fill 0x41c2f8) and ComputerTaskForceEnd 0x41cf43 draw none.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8; push ebx; push esi; push edi ; 0x450b7e-0x450b86
ptr task_force = argument 1     # the Attack or Ghosts task force record (0x84 bytes) ; 0x450b87
if u32[task_force + 0x20] == 0     # split countdown not running  ; 0x450b8a-0x450b8e
    u32 draw = FirstGeneratorNext 0x440696()                     ; 0x450b90
    u32[task_force + 0x20] = (draw & 7) + 3     # 3 to 10 turns  ; 0x450b95-0x450b9b
    return 0     # jumps to the shared exit                      ; 0x450b9e, 0x450cc1
end
u32[task_force + 0x20] = u32[task_force + 0x20] - 1              ; 0x450ba3
if u32[task_force + 0x20] != 0, return 0     # still counting down ; 0x450ba6, 0x450cc1
# two Suicide task forces with the same player (+ 0xa), region (+ 0xc), enemy (+ 0x8), destination (+ 0x10) and weight (+ 0xe)
ptr first_suicide = ComputerTaskForceCreate 0x41cec4(sx16(i16[task_force + 0xa]), sx16(i16[task_force + 0xc]), sx16(i16[task_force + 0x8]), u32[task_force + 0x10], 14, sx16(i16[task_force + 0xe]))     # 0 when no slot was claimed ; 0x450bac-0x450bca
ptr second_suicide = ComputerTaskForceCreate 0x41cec4(sx16(i16[task_force + 0xa]), sx16(i16[task_force + 0xc]), sx16(i16[task_force + 0x8]), u32[task_force + 0x10], 14, sx16(i16[task_force + 0xe])) ; 0x450bcd-0x450beb
if first_suicide == 0 or second_suicide == 0     # either failed  ; 0x450bee-0x450bf8
    if first_suicide != 0, ComputerTaskForceEnd 0x41cf43(first_suicide) ; 0x450bfa-0x450c03
    if second_suicide != 0, ComputerTaskForceEnd 0x41cf43(second_suicide) ; 0x450c08-0x450c11
    return 0                                                     ; 0x450c16-0x450c18
end
i32 slot = 0                                                     ; 0x450c1d
while slot < 16 (signed)     # tested at the end of each pass; the first pass always runs; slot & 1 is tested here ; 0x450c1f
    if (slot & 1) != 0     # the test is the loop's first instruction ; 0x450c25
        ptr target = first_suicide     # odd slots go to the first   ; 0x450c27-0x450c2a
    else
        ptr target = second_suicide     # even slots go to the second ; 0x450c2c
    end
    if u32[task_force + slot * 4 + 0x44] != 0     # the slot holds a unit pointer ; 0x450c2f-0x450c34
        i32 target_slot = 0                                      ; 0x450c36
        while target_slot < 16 (signed)     # tested at the end of each pass; the first pass always runs ; 0x450c38
            if u32[target + target_slot * 4 + 0x44] == 0     # compared at the loop's top; no unit pointer there (the slot 16-bit value may be a want) ; 0x450c3d
                u16[target + target_slot * 2 + 0x24] = u16[task_force + slot * 2 + 0x24]     # member 16-bit value: unit number ; 0x450c3f-0x450c44
                u32[target + target_slot * 4 + 0x44] = u32[task_force + slot * 4 + 0x44]     # unit pointer ; 0x450c49-0x450c4d
                ptr player_task_forces = 0x4b6904 + sx16(i16[task_force + 0xa]) * 0x420     # signed, lower 32 bits kept ; 0x450c51-0x450c5b
                i32 task_force_number = (target - player_task_forces) / 0x84     # signed, rounds toward zero, quotient kept; slot 0 to 7 ; 0x450c61-0x450c70
                u16[u32[target + target_slot * 4 + 0x44] + 0x36] = trunc16(task_force_number + 1)     # unit + 0x36 task-force number ; 0x450c71-0x450c76
                ptr template = 0x476b30 + u32[task_force] * 64     # kind's template row, 16 32-bit numbers (class wanted per slot) ; 0x450c7a-0x450c7f
                u16[task_force + slot * 2 + 0x24] = trunc16(0 - u16[template + slot * 4])     # the old slot wants its template class again ; 0x450c84-0x450c8b
                u32[task_force + slot * 4 + 0x44] = 0                    ; 0x450c90-0x450c92
                go to next_slot     # leaves the inner loop      ; 0x450c96
            end
            target_slot = target_slot + 1                        ; 0x450c98
        end     # loop test: target_slot < 16 (signed); with no free slot the unit stays ; 0x450c99-0x450c9c
    end
    next_slot: slot = slot + 1                                   ; 0x450c9e
end     # loop test: slot < 16 (signed)                          ; 0x450c9f-0x450ca2
u32[first_suicide + 0x14] = 0     # Suicide countdown            ; 0x450ca8-0x450cad
u32[second_suicide + 0x14] = 1                                   ; 0x450cb0-0x450cb3
return 1     # split                                             ; 0x450cba-0x450cbf
frame pop edi; pop esi; pop ebx; pop ecx; pop ecx; pop ebp; ret 4 ; 0x450cc3-0x450cc9
```
