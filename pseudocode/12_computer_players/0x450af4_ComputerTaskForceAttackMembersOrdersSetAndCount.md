# 0x450af4 ComputerTaskForceAttackMembersOrdersSetAndCount
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x450af4 |
| Name | ComputerTaskForceAttackMembersOrdersSetAndCount |
| Range | 0x450af4-0x450b7e 138 sha256:eaed34bb5b497dde561b412215b75dea8a250adc4ff65b20f3fbf5d0efee93c6 |
| System | 12 |
| File | 12_computer_players/0x450af4_ComputerTaskForceAttackMembersOrdersSetAndCount.md |
| Status | written |
| Build order | 24 |
| Tracker | 1790 |
| Rules | F33.15 |
| Arguments | stdcall ret 4; task_force:ptr@[ebp+8] (the Attack or Ghosts task-force record, kind 3 or 9) |
| Returns | i32@eax the number of filled slots (member value above 0), counted before empty Sea Transports leave and before the Platform takeover |
| Reads | task_force+0x24:i16 member values, 16 (above 0 a filled slot); task_force+0x44:ptr member unit pointers, 16; unit+0x6:i8 unit type (12 Sea Transport); unit+0x48:ptr cargo slots, 3 (carried unit, 0 none; read for a Sea Transport only) |
| Writes | unit+0x36:u16 task-force number + 1 (set to 0 for an empty Sea Transport); task_force+0x44:ptr member unit pointer (set to 0 for an empty Sea Transport); task_force+0x24:i16 member value (set to 0 for an empty Sea Transport); unit+0x24:u8 battle order (set to 0 Attack Normal for each member that is not a Sea Transport); unit+0x26:u8 retreat % (set to 100 for each member that is not a Sea Transport) |
| Random | none |
| Calls | 0x4463e1 SendUnitOrdersAndName; 0x45020c ComputerTaskForceAttackPlatformsTakeOver |
| Called by | 0x450d1b ComputerTaskForceAttackAndGhostsAction |
| Data | none |
| Tests | T3-0x450af4-01 |

## What it does

Counts the filled slots of an Attack or Ghosts task force and readies its members: an empty Sea Transport (no unit in its 3 cargo slots) leaves (its +0x36, the slot pointer and the slot 16-bit value become 0), a loaded one is left as it is, and every other member gets battle order Attack Normal and retreat 100 and has its orders sent (0x4463e1). Then the task force takes over Platform task forces (0x45020c), and the count from before is returned.

## How it is used

Called once per turn by the Attack and Ghosts act step 0x450d1b (phase 1), which keeps the count for its slot tests (8 or more slots, 6 or more with one territory, 4 or more once started) before a split into Suicide task forces and the strike roll.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x450af4-0x450af9
ptr task_force = argument 1     # the Attack or Ghosts task-force record ; 0x450afa
i32 filled_slots = 0                                             ; 0x450afd
i32 slot = 0                                                     ; 0x450aff
while slot < 16 (signed)     # tested at the end of each pass; the first pass always runs ; 0x450b6a-0x450b6d
    if sx16(i16[task_force + 0x24 + slot * 2]) > 0 (signed)     # member 16-bit value: above 0 is a filled slot ; 0x450b01-0x450b07
        filled_slots = filled_slots + 1     # counted before an empty Sea Transport leaves ; 0x450b09
        ptr unit = u32[task_force + 0x44 + slot * 4]     # read with no test for 0 ; 0x450b0a
        if sx8(i8[unit + 0x6]) == 12     # unit type 12, Sea Transport ; 0x450b0e-0x450b15
            i32 carries_a_unit = 0                               ; 0x450b17
            i32 cargo_slot = 0                                   ; 0x450b19
            while cargo_slot < 3 (signed)     # tested at the end of each pass; the first pass always runs ; 0x450b2c-0x450b2f
                ptr transport = u32[task_force + 0x44 + slot * 4]     ; 0x450b1b
                if u32[transport + 0x48 + cargo_slot * 4] != 0, carries_a_unit = 1     # cargo slot holds a unit ; 0x450b1f-0x450b26
                cargo_slot = cargo_slot + 1                      ; 0x450b2b
            end
            if carries_a_unit == 0     # an empty Sea Transport leaves the task force; a loaded one is left as it is ; 0x450b31-0x450b33
                transport = u32[task_force + 0x44 + slot * 4]    ; 0x450b35
                u16[transport + 0x36] = 0     # the unit's task-force number + 1: now in no task force (not sent to the other machines) ; 0x450b39
                u32[task_force + 0x44 + slot * 4] = 0     # member pointer ; 0x450b3f-0x450b41
                u16[task_force + 0x24 + slot * 2] = 0     # member 16-bit value 0: the slot wants no unit; then on to the next slot ; 0x450b45-0x450b4c
            end
        else
            u8[u32[task_force + 0x44 + slot * 4] + 0x24] = 0     # battle order 0, Attack Normal ; 0x450b4e-0x450b52
            u8[u32[task_force + 0x44 + slot * 4] + 0x26] = 100     # retreat % ; 0x450b56-0x450b5a
            SendUnitOrdersAndName 0x4463e1(u32[task_force + 0x44 + slot * 4], 0)     # sends the orders, the mission as the unit holds it; no name ; 0x450b5e-0x450b64
        end
    end
    slot = slot + 1                                              ; 0x450b69
end
ComputerTaskForceAttackPlatformsTakeOver 0x45020c(task_force)     ; 0x450b6f-0x450b70
return filled_slots     # the Platform members just taken over are not counted ; 0x450b75
frame pop edi; pop esi; pop ebx; pop ebp; ret 4                  ; 0x450b77-0x450b7b
```
