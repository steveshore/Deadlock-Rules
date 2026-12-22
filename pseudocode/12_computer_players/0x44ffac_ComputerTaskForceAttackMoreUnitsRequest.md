# 0x44ffac ComputerTaskForceAttackMoreUnitsRequest
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44ffac |
| Name | ComputerTaskForceAttackMoreUnitsRequest |
| Range | 0x44ffac-0x45009c 240 sha256:7e34218b9a800eb798abd7132ff6d3d6ac75e54e4dcf72fec6e50c83a8b0668d |
| System | 12 |
| File | 12_computer_players/0x44ffac_ComputerTaskForceAttackMoreUnitsRequest.md |
| Status | written |
| Build order | 0 |
| Tracker | 1776 |
| Rules | F33.15 |
| Arguments | stdcall ret 8; task_force:ptr@[ebp+8] (task-force record, 0x84 bytes, kind 3 Attack or 9 Ghosts); shortfall:i32@[ebp+0xc] (enemy strength less own and wanted strength, E - (S + W); never read) |
| Returns | i32@eax 1 when a wanted unit was added to an empty slot, else 0 |
| Reads | task_force + 0 (u32 kind), + 0x24 (16 i16 member values: unit number, - class wanted, 0 empty), + 0x44 (16 member pointers); unit + 7 (i8 class) of each member |
| Writes | task_force + 0x24 + 2 x slot (i16 member value: - 6, - 7, - 1 or - 2 in the first empty slot, or 0 for each wanted slot dropped); local class counts, 11 32-bit numbers (cleared by 0x45f34c) |
| Random | none |
| Calls | 0x45f34c |
| Called by | 0x450d1b ComputerTaskForceAttackAndGhostsAction |
| Data | none |
| Tests | T3-0x44ffac-01 |

## What it does

Counts the task force's used member slots (units and wanted classes) and, per class, its units and wanted units. With exactly 4 used slots and an empty slot, a non-Ghosts task force wants a Command Corps (- 6); otherwise with fewer than 12 used and an empty slot, the first empty slot wants a Scout (- 7) for Ghosts, else artillery (- 2) when twice its artillery count is below its infantry count, else infantry (- 1); with more than 12 used it empties the first (used - 12) wanted slots in slot order and adds nothing.

## How it is used

Called by the Attack and Ghosts step 0x450d1b while own plus wanted strength is below the target's (S + W < E), once and then again after each addition until it adds nothing or the strength suffices.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x30; push ebx; push esi; push edi ; 0x44ffac-0x44ffb4
ptr task_force = argument 1     # task-force record (0x84 bytes); argument 2, the strength still short, is never read ; 0x44ffb5
i32 added = 0     # local_0x4: the result                         ; 0x44ffb8-0x44ffba
i32 empty_slot = -1     # first member slot holding 0            ; 0x44ffbd
i32 slots_used = 0     # slots holding a unit or a wanted class   ; 0x44ffc0
call 0x45f34c(address of class_counts, 0, 0x2c)     # C runtime memset: i32 class_counts[11] at local_0x30, one per unit class 0 to 10, set to 0 ; 0x44ffc2-0x44ffcf
i32 slot = 0                                                     ; 0x44ffd2
while slot < 16 (signed)     # tested at the end of each pass; the first pass always runs ; 0x450009-0x45000c
{
    if i16[task_force + 0x24 + slot * 2] > 0 (signed)     # member 16-bit value: a unit's number ; 0x44ffd4-0x44ffda
    {
        slots_used = slots_used + 1                              ; 0x44ffdc
        i32 class = sx8(i8[u32[task_force + 0x44 + slot * 4] + 7])     # member pointer, unit + 7 class ; 0x44ffdd-0x44ffe1
        class_counts[class] = class_counts[class] + 1            ; 0x44ffe5-0x44ffe9
    }
    else if i16[task_force + 0x24 + slot * 2] < 0 (signed)     # a class still wanted (- class) ; 0x44ffeb-0x44fff1
    {
        slots_used = slots_used + 1                              ; 0x44fff3
        class = 0 - sx16(i16[task_force + 0x24 + slot * 2])     # the wanted class ; 0x44fff4-0x44fff9
        class_counts[class] = class_counts[class] + 1            ; 0x44fffb-0x44ffff
    }
    else if empty_slot == -1, empty_slot = slot     # the first empty slot ; 0x450001-0x450006
    slot = slot + 1                                              ; 0x450008
}
if slots_used == 4 and empty_slot != -1 and u32[task_force + 0] != 9     # kind 9 Ghosts ; 0x45000e-0x45001b
{
    i16[task_force + 0x24 + empty_slot * 2] = -6     # wants a Command Corps (class 6) ; 0x45001d
    added = 1                                                    ; 0x450024-0x45002b
}
else if slots_used < 12 (signed) and empty_slot != -1            ; 0x45002d-0x450035
{
    if u32[task_force + 0] == 9     # Ghosts                     ; 0x450037-0x45003a
        i32 wanted_class = 7     # Scout                         ; 0x45003c-0x450041
    else if class_counts[2] * 2 >= class_counts[1] (signed)     # artillery x 2 against infantry ; 0x450043-0x45004b
        wanted_class = 1     # infantry                          ; 0x45004d-0x450052
    else
        wanted_class = 2     # artillery                         ; 0x450054
    end
    i16[task_force + 0x24 + empty_slot * 2] = trunc16(0 - wanted_class)     # the slot wants that class ; 0x450059-0x45005c
    added = 1                                                    ; 0x450061-0x450068
}
else if slots_used > 12 (signed)                                 ; 0x45006a-0x45006d
{
    i32 to_drop = slots_used - 12                                ; 0x45006f
    slot = 0                                                     ; 0x450072-0x450074
    while slot < 16 (signed) and to_drop > 0 (signed)     # tested first ; 0x450087-0x45008e
    {
        if i16[task_force + 0x24 + slot * 2] < 0 (signed)     # a wanted slot, in slot order ; 0x450076-0x45007c
        {
            i16[task_force + 0x24 + slot * 2] = 0     # no longer wanted ; 0x45007e
            to_drop = to_drop - 1                                ; 0x450085
        }
        slot = slot + 1                                          ; 0x450086
    }
}
return added                                                     ; 0x450090
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 8    ; 0x450093-0x450099
```
