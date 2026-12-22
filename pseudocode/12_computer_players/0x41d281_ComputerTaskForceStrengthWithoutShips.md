# 0x41d281 ComputerTaskForceStrengthWithoutShips
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41d281 |
| Name | ComputerTaskForceStrengthWithoutShips |
| Range | 0x41d281-0x41d32c 171 sha256:b5a8d3f6142da8f912015b357dcc165aa1a8182fd27e138e330119bb015017e2 |
| System | 12 |
| File | 12_computer_players/0x41d281_ComputerTaskForceStrengthWithoutShips.md |
| Status | written |
| Build order | 5 |
| Tracker | 659 |
| Rules | F33.15 |
| Arguments | stdcall ret 8; task_force:ptr@[ebp+8] (task-force record, 0x84 bytes); wanted_strength:ptr@[ebp+0xc] (32-bit number that receives the strength of the units still wanted) |
| Returns | i32@eax the summed strength of the members that do not move by sea; also writes the wanted units' strength through argument 2 |
| Reads | task_force+0xa:i16 player; task_force+0x24:i16 member values, 16 (unit number, -class for a unit still wanted, 0 empty); task_force+0x44:ptr member unit pointers, 16; unit+0x6:i8 unit type; 0x476b08:u32 wanted unit types, 10 (unit type standing for wanted class 0 to 9); 0x498551:i8 unit table byte 17 move type (1 ground, 2 sea, 3 air; 0x498540 + 24 x type) |
| Writes | wanted_strength:u32 (argument 2) the strength of the wanted units whose table type does not move by sea |
| Random | none |
| Calls | 0x45f34c; 0x4239ff StrengthOfMapUnit; 0x423a76 StrengthOfNewUnitOfType |
| Called by | 0x4506ff ComputerTaskForceAttackTargetChoose; 0x450d1b ComputerTaskForceAttackAndGhostsAction |
| Data | units.csv; computer_players.json#tables.wanted_unit_types |
| Tests | T3-0x41d281-01 |

## What it does

Sums, over the 16 member slots of a task force, the strength of each member unit that does not move by sea (0x4239ff), and, for each slot that is empty or holds a sea unit and whose member 16-bit value is -k, the strength of a new unit of type 0x476b08[k] for the task force's player (0x423a76) unless that type moves by sea (only k = 4). Returns the first sum and writes the second through argument 2; the sibling ComputerTaskForceStrength 0x41d20c is the same without the sea test.

## How it is used

Gives S (returned) and W (argument 2) of an Attack or Ghosts task force in 0x450d1b and in 0x4506ff (F33.15 .324972).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x60; push ebx; push esi; push edi ; 0x41d281-0x41d289
ptr task_force = argument 1     # the task-force record (0x84 bytes) ; 0x41d28a
i32 member_strength = 0                                          ; 0x41d28d
i32 wanted_strength = 0     # kept in local_0x4                  ; 0x41d28f-0x41d291
call 0x45f34c(address of local_0x60, 0, 0x5c)     # C runtime memset: clears a 92-byte local buffer that is never read ; 0x41d294-0x41d2a1
i32 slot = 0                                                     ; 0x41d2a4
while slot < 16 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41d2a6
    ptr member = u32[task_force + 0x44 + slot * 4]     # member unit pointer, 0 when the slot holds no unit ; 0x41d2a6-0x41d2ab
    if member != 0 and sx8(i8[0x498551 + sx8(i8[member + 0x6]) * 24]) != 2     # unit table byte 17 move type of the unit's type: 2 sea ; 0x41d2ad-0x41d2c3
        member_strength = member_strength + StrengthOfMapUnit 0x4239ff(member) ; 0x41d2c5-0x41d2ce
        go to next_slot                                          ; 0x41d2d0
    end
    # an empty slot, or a member that moves by sea: the member 16-bit value is looked at instead
    if i16[task_force + 0x24 + slot * 2] < 0 (signed)     # member 16-bit value -k: a unit of class k still wanted ; 0x41d2d2-0x41d2d8
        i32 wanted_type = u32[0x476b08 + (0 - sx16(i16[task_force + 0x24 + slot * 2])) * 4]     # unit type standing for wanted class k ; 0x41d2da-0x41d2e1
        if sx8(i8[0x498551 + wanted_type * 24]) != 2     # the type does not move by sea ; 0x41d2e8-0x41d2f6
            # the member 16-bit value and the table are read again for the call
            wanted_strength = wanted_strength + StrengthOfNewUnitOfType 0x423a76(sx16(i16[task_force + 0xa]) player, u32[0x476b08 + (0 - sx16(i16[task_force + 0x24 + slot * 2])) * 4] type) ; 0x41d2f8-0x41d310
        end
    end
    next_slot: slot = slot + 1                                   ; 0x41d313
end     # loop test: slot < 16 (signed)                          ; 0x41d314-0x41d317
u32[argument 2] = wanted_strength     # the second result, through the pointer ; 0x41d319-0x41d31f
return member_strength                                           ; 0x41d321
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 8    ; 0x41d323-0x41d329
```
