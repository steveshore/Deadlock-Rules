# 0x450a29 ComputerTaskForceAttackFallbackDestinationSet
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x450a29 |
| Name | ComputerTaskForceAttackFallbackDestinationSet |
| Range | 0x450a29-0x450af4 203 sha256:0b9b254bf03f85406c9a226a7550912bbf54e3a574bee1170aef756c4bb64d26 |
| System | 12 |
| File | 12_computer_players/0x450a29_ComputerTaskForceAttackFallbackDestinationSet.md |
| Status | written |
| Build order | 6 |
| Tracker | 1789 |
| Rules | F33.15 |
| Arguments | stdcall ret 4; task_force:ptr@[ebp+8] (the Attack or Ghosts task-force record, which has no target) |
| Returns | none |
| Reads | task_force+0x8:i16 enemy player; task_force+0xa:i16 player; task_force+0x10:ptr destination territory; task_force+0x24:i16 member values, 16; task_force+0x44:ptr member unit pointers, 16; unit+0x6:i8 unit type (12 Sea Transport); territory+0x22:i8 continent number; territory+0x66:i8 seen level per player (7 bytes, 0 to 4); territory+0x5f6:i16 defense-building count; 0x4b8f90:i32 continent records + 0x18 level per player (4 bytes per player; 7 City Center, else 6 Housing, else 5 or less, as 0x420332 sets it; 0x14e-byte records from 0x4b8f78) |
| Writes | task_force+0x10:ptr destination territory (the territory found, or 0); task_force+0x24:u16 member value of the first empty slot (set to -4, wants class 4 Sea Transport) |
| Random | none |
| Calls | 0x45009c ComputerTaskForceAttackEnemyLandTerritoryFind; 0x45054e ComputerTaskForceAttackTransportOwnedCheck; 0x4500ff ComputerTaskForceSoftenForTerritoryRequest |
| Called by | 0x450d1b ComputerTaskForceAttackAndGhostsAction |
| Data | none |
| Tests | T3-0x450a29-01 |

## What it does

The no-target step of an Attack or Ghosts task force: sets its destination to the enemy land territory 0x45009c finds (stopping when there is none); when the player's level on that continent is below 6 and the player owns no Sea Transport anywhere (0x45054e), the first empty slot wants a Sea Transport (-4), unless some slot already wants one or holds one. Then, when the player has seen the destination at level 3 or more and it has a defense building, it asks 0x4500ff for a Soften task force there (one is created unless a Soften or Pummel task force already has that destination).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                 ; 0x450a29-0x450a2d
ptr task_force = argument 1     # the Attack or Ghosts task-force record, which has no target ; 0x450a2e
ptr destination = ComputerTaskForceAttackEnemyLandTerritoryFind 0x45009c(sx16(i16[task_force + 0x8]) enemy, sx16(i16[task_force + 0xa]) player) ; 0x450a31-0x450a3b
u32[task_force + 0x10] = destination     # task force + 0x10 destination territory ; 0x450a40
if destination == 0, return     # the enemy has no land territory: jumps to the frame exit ; 0x450a43-0x450a45
i32 transport_slot = -1                                          ; 0x450a4b
# continent level of the task force's player on the destination's continent: 7 City Center, else 6 Housing, else 5 or less (0x420332), so below 6 means neither there
if i32[0x4b8f90 + sx8(i8[u32[task_force + 0x10] + 0x22]) * 0x14e + sx16(i16[task_force + 0xa]) * 4] < 6 (signed)     # continent record + 0x18 + 4 x player; the index is continent x 0xa7 16-bit values ; 0x450a4e-0x450a6a
    if ComputerTaskForceAttackTransportOwnedCheck 0x45054e(sx16(i16[task_force + 0xa]) player) == 0     # the player owns no Sea Transport anywhere ; 0x450a6c-0x450a78
        # find the first empty slot; a slot that already wants a Sea Transport, or holds one, cancels the want
        i32 slot = 0                                             ; 0x450a7a
        while slot < 16 (signed)     # tested at the end of each pass; the first pass always runs ; 0x450a7c
            if i16[task_force + 0x24 + slot * 2] == 0 and transport_slot == -1     # member 16-bit value 0: an empty slot ; 0x450a7c-0x450a87
                transport_slot = slot                            ; 0x450a89
            end
            if i16[task_force + 0x24 + slot * 2] == -4     # this slot already wants class 4 Sea Transport ; 0x450a8b-0x450a91
                transport_slot = -1                              ; 0x450aa7
                go to want_transport     # leaves the loop         ; 0x450aaa
            end
            ptr member = u32[task_force + 0x44 + slot * 4]     # member unit pointer ; 0x450a93-0x450a98
            if member != 0 and sx8(i8[member + 0x6]) == 12     # the member is a Sea Transport (unit type 12); the pointer is read again ; 0x450a9a-0x450aa5
                transport_slot = -1     # the same instruction as above ; 0x450aa7
                go to want_transport     # leaves the loop         ; 0x450aaa
            end
            slot = slot + 1                                      ; 0x450aac
        end     # loop test: slot < 16 (signed)                  ; 0x450aad-0x450ab0
        want_transport: if transport_slot != -1     # -1: no empty slot, or a Sea Transport already held or wanted ; 0x450ab2-0x450ab5
            u16[task_force + 0x24 + transport_slot * 2] = 0xfffc     # member 16-bit value -4: the slot wants a Sea Transport ; 0x450ab7
        end
    end
end
# a Soften request when the player has seen the destination at level 3 or more and it has defense buildings
if sx8(i8[u32[task_force + 0x10] + 0x66 + sx16(i16[task_force + 0xa])]) >= 3 (signed)     # territory + 0x66 seen level per player ; 0x450abe-0x450acd
    if i16[u32[task_force + 0x10] + 0x5f6] > 0 (signed)     # territory + 0x5f6 defense-building count ; 0x450acf-0x450ada
        ComputerTaskForceSoftenForTerritoryRequest 0x4500ff(sx16(i16[task_force + 0xa]) player, sx16(i16[task_force + 0x8]) enemy, u32[task_force + 0x10] destination)     # finds a Soften or Pummel task force on the destination, or creates a Soften task force; the result is dropped ; 0x450adc-0x450ae9
    end
end
frame pop esi; pop ebx; pop ebp; ret 4                           ; 0x450aee-0x450af1
```
