# 0x41e307 ComputerTaskForceSoftenAction
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41e307 |
| Name | ComputerTaskForceSoftenAction |
| Range | 0x41e307-0x41e4e3 476 sha256:581bf25cb2cb4aee7f451685708a78740aee1ce4f7c4c5fe97a704a3db6413be |
| System | 12 |
| File | 12_computer_players/0x41e307_ComputerTaskForceSoftenAction.md |
| Status | written |
| Build order | 26 |
| Tracker | 686 |
| Rules | F33.15 |
| Arguments | stdcall ret 4; task_force:ptr@[ebp+8] (a Soften task-force record, 0x84 bytes, 0x4b6904 + 0x420 x player + 0x84 x index) |
| Returns | none (eax keeps what the last call left) |
| Reads | 0x498d4c:i16 Rocketry known-by-player bits (technology 9); task_force + 0xa (i16 player number), + 0x10 (ptr destination territory record, 0 none), + 0x1c (u32 has struck), + 0x24 + 2 x slot (i16 member value: above 0 a unit's number, minus the class still wanted, 0 empty), + 0x44 + 4 x slot (ptr member unit), 16 slots; territory + 0x20 (i8 owner), + 0x5f6 (i16 defense-building count the player sees); unit + 0x7 (i8 class, 3 aircraft) |
| Writes | task_force + 0x1c (u32 has struck: 1 when it moves in, else 0), + 0x24 + 2 x slot (i16 member value: an empty slot set to -9, a wanted warhead -9 and a wanted aircraft -3 switched into each other); unit + 0x24 (u8 battle order: 3 Attack Units Only or 0 Attack Normal), + 0x26 (u8 retreat %: 20 or 100), of each aircraft member; local 0x4 (16), 0x8 (defense count), 0xc (wanted units' strength from 0x41d20c) |
| Random | none |
| Calls | 0x41cf43 ComputerTaskForceEnd; 0x41d0f1 ComputerTaskForceOfKindFind; 0x41d0d0 ComputerTaskForceFirstMemberFind; 0x41d20c ComputerTaskForceStrength; 0x41e24f ComputerTaskForceNonShipMembersReachDestinationCheck; 0x41c4b0 ComputerTaskForceMembersMove |
| Called by | 0x41ef29 ComputerTaskForceActionStep |
| Data | none |
| Tests |  |

## What it does

The phase 0 action of a Soften task force (kind 7): it ends once it has struck, with no destination, or when the destination is its player's own; else its empty slots are set to want one unit per defense seen there (at most 16 slots in use in all), as warheads when the player knows Rocketry and has no Pummel task force and as aircraft otherwise. With members, when no wanted unit is missing (wanted strength 0) and every non-ship member can reach the destination, its aircraft get Attack Units Only and retreat 20, +0x1c is set and it moves with route flag 0; otherwise its aircraft get Attack Normal and retreat 100, +0x1c is cleared and it moves with route flag 1; with no member +0x1c is cleared and it waits.

## How it is used

Called by the task-force action step 0x41ef29 (jump table 0x41ef4c) for kind 7 in phase 0. Its +0x1c is read by ComputerTaskForceSoftenForTerritoryRequest 0x4500ff, which ends a Soften task force that has struck when an Attack or Ghosts task force asks for one on the same destination.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0xc; push ebx                 ; 0x41e307-0x41e30d
ptr task_force = argument 1     # a Soften task-force record, 0x84 bytes ; 0x41e30e
i32 slots_in_use = 0                                                  ; 0x41e311
# it ends once it has struck (+0x1c set), with no destination, or when the destination is the task force's player's own
if u32[task_force + 0x1c] != 0 or u32[task_force + 0x10] == 0 or sx8(i8[u32[task_force + 0x10] + 0x20]) == sx16(i16[task_force + 0xa])     # has struck; destination territory; its owner; the task force's player ; 0x41e313-0x41e32c
{
    ComputerTaskForceEnd 0x41cf43(task_force)                         ; 0x41e32e-0x41e32f
    return     # through the shared exit at 0x41e4dc                  ; 0x41e334
}
# count the slots in use: a member 16-bit value that is not 0 (a unit's number, or minus the class still wanted)
i32 slot = 0                                                          ; 0x41e339
while slot < 16 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41e345-0x41e348
{
    if u16[task_force + 0x24 + slot * 2] != 0, slots_in_use = slots_in_use + 1     # member 16-bit value ; 0x41e33b-0x41e343
    slot = slot + 1                                                   ; 0x41e344
}
i32 slot_limit = 16     # local 0x4                                   ; 0x41e34a
i32 defense_count = sx16(i16[u32[task_force + 0x10] + 0x5f6])     # local 0x8; defense-building count the player sees in the destination ; 0x41e351-0x41e35b
i32 slots_to_want = min(defense_count, slot_limit) (signed; read through a pointer to the smaller local, slot_limit on a tie) - slots_in_use ; 0x41e35e-0x41e372
if slots_to_want > 0 (signed)                                         ; 0x41e374-0x41e376
{
    slot = 0     # jumps to the loop test first                       ; 0x41e378-0x41e37a
    while slot < 16 (signed) and slots_to_want > 0 (signed)     # tested before each pass ; 0x41e38d-0x41e394
    {
        if u16[task_force + 0x24 + slot * 2] == 0                     ; 0x41e37c-0x41e382
        {
            u16[task_force + 0x24 + slot * 2] = 0xfff7     # -9: wants a warhead (class 9) ; 0x41e384
            slots_to_want = slots_to_want - 1                         ; 0x41e38b
        }
        slot = slot + 1                                               ; 0x41e38c
    }
}
i32 player_bit = 1 << trunc8(u16[task_force + 0xa])     # the player's bit; the shift count is taken mod 32 ; 0x41e396-0x41e39f
# the task force's player does not know Rocketry, or already has a Pummel task force (kind 12): every wanted warhead becomes a wanted aircraft
if (player_bit & sx16(i16[0x498d4c])) == 0 or ComputerTaskForceOfKindFind 0x41d0f1(sx16(i16[task_force + 0xa]), 12) != 0     # 0x498d4c Rocketry known-by-player bits (technology 9) ; 0x41e3a1-0x41e3ba
{
    slot = 0                                                          ; 0x41e3bc
    while slot < 16 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41e3ce-0x41e3d3
    {
        if u16[task_force + 0x24 + slot * 2] == 0xfff7, u16[task_force + 0x24 + slot * 2] = 0xfffd     # -9 warhead becomes -3 aircraft ; 0x41e3be-0x41e3c6
        slot = slot + 1                                               ; 0x41e3cd
    }
}
else
{
    slot = 0                                                          ; 0x41e3d5
    while slot < 16 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41e3e7-0x41e3ea
    {
        if u16[task_force + 0x24 + slot * 2] == 0xfffd, u16[task_force + 0x24 + slot * 2] = 0xfff7     # -3 aircraft becomes -9 warhead ; 0x41e3d7-0x41e3df
        slot = slot + 1                                               ; 0x41e3e6
    }
}
if ComputerTaskForceFirstMemberFind 0x41d0d0(task_force) != 0     # it has a member ; 0x41e3ec-0x41e3f4
{
    ComputerTaskForceStrength 0x41d20c(task_force, address of u32 wanted_strength)     # wanted_strength is local 0xc and receives the wanted units' strength; the members' strength returned is not used ; 0x41e3fa-0x41e3ff
    if wanted_strength == 0                                           ; 0x41e404-0x41e408
    {
        if ComputerTaskForceNonShipMembersReachDestinationCheck 0x41e24f(task_force) != 0     # every non-ship member can reach the destination ; 0x41e40e-0x41e416
        {
            # it moves in: its aircraft get Attack Units Only and retreat 20
            slot = 0                                                  ; 0x41e418
            while slot < 16 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41e440-0x41e443
            {
                if i16[task_force + 0x24 + slot * 2] > 0 (signed) and sx8(i8[u32[task_force + 0x44 + slot * 4] + 0x7]) == 3     # a member unit whose class is 3 aircraft ; 0x41e41a-0x41e42d
                {
                    u8[u32[task_force + 0x44 + slot * 4] + 0x24] = 3     # battle order 3 Attack Units Only ; 0x41e42f-0x41e433
                    u8[u32[task_force + 0x44 + slot * 4] + 0x26] = 0x14     # retreat 20 % ; 0x41e437-0x41e43b
                }
                slot = slot + 1                                       ; 0x41e43f
            }
            u32[task_force + 0x1c] = 1     # has struck               ; 0x41e445
            ComputerTaskForceMembersMove 0x41c4b0(task_force, 0, 0)     # route flag 0, every member ; 0x41e44c-0x41e456
        }
        else
        {
            u32[task_force + 0x1c] = 0                                ; 0x41e45b-0x41e45d
            slot = 0                                                  ; 0x41e460
            while slot < 16 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41e488-0x41e48b
            {
                if i16[task_force + 0x24 + slot * 2] > 0 (signed) and sx8(i8[u32[task_force + 0x44 + slot * 4] + 0x7]) == 3     # a member unit whose class is 3 aircraft ; 0x41e462-0x41e475
                {
                    u8[u32[task_force + 0x44 + slot * 4] + 0x24] = 0     # battle order 0 Attack Normal ; 0x41e477-0x41e47b
                    u8[u32[task_force + 0x44 + slot * 4] + 0x26] = 0x64     # retreat 100 % ; 0x41e47f-0x41e483
                }
                slot = slot + 1                                       ; 0x41e487
            }
            ComputerTaskForceMembersMove 0x41c4b0(task_force, 1, 0)     # route flag 1, every member ; 0x41e48d-0x41e497
        }
    }
    else
    {
        # units are still wanted: the same steps as above, a second copy in the code
        u32[task_force + 0x1c] = 0                                    ; 0x41e499-0x41e49b
        slot = 0                                                      ; 0x41e49e
        while slot < 16 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41e4c6-0x41e4c9
        {
            if i16[task_force + 0x24 + slot * 2] > 0 (signed) and sx8(i8[u32[task_force + 0x44 + slot * 4] + 0x7]) == 3     # a member unit whose class is 3 aircraft ; 0x41e4a0-0x41e4b3
            {
                u8[u32[task_force + 0x44 + slot * 4] + 0x24] = 0     # battle order 0 Attack Normal ; 0x41e4b5-0x41e4b9
                u8[u32[task_force + 0x44 + slot * 4] + 0x26] = 0x64     # retreat 100 % ; 0x41e4bd-0x41e4c1
            }
            slot = slot + 1                                           ; 0x41e4c5
        }
        ComputerTaskForceMembersMove 0x41c4b0(task_force, 1, 0)     # route flag 1, every member ; 0x41e4cb-0x41e4d5
    }
}
else
{
    u32[task_force + 0x1c] = 0     # no member: it waits              ; 0x41e4d7-0x41e4d9
}
frame pop ebx; mov esp, ebp; pop ebp; ret 4                           ; 0x41e4dc-0x41e4e0
```
