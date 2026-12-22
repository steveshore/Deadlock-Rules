# 0x4505c0 ComputerTaskForceStrike
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4505c0 |
| Name | ComputerTaskForceStrike |
| Range | 0x4505c0-0x450634 116 sha256:1eaddffb517761d426c2aaef625fc33d0796da287bbb10c20baba82868bc4c8c |
| System | 12 |
| File | 12_computer_players/0x4505c0_ComputerTaskForceStrike.md |
| Status | written |
| Build order | 26 |
| Tracker | 1786 |
| Rules | F33.15 |
| Arguments | stdcall ret 8; task_force:ptr@[ebp+8] (task-force record, 0x84 bytes, in 0x4b6904); route_flag:i32@[ebp+0xc] (passed to 0x41c4b0 when the task force only moves: 1 Attack, 0 Ghosts and Suicide) |
| Returns | none |
| Reads | 0x57e4a8:i8 strike lock (-1 none, else the player holding it); 0x47fb5c:u8 computer flags (0x40 computers ally against humans); 0x57e854-0x57e870:i32 finished City Center count per colony slot (7, indexed by the enemy); 0x57e870:i32 City Center victory target; task force + 0x8 (i16 enemy), + 0xa (u8 own player), + 0x10 (u32 destination) |
| Writes | 0x57e4a8:u8 strike lock (set to the task force's player); task force + 0x18 (u32 committed, set to 1) |
| Random | none |
| Calls | 0x41e24f ComputerTaskForceNonShipMembersReachDestinationCheck; 0x41c4b0 ComputerTaskForceMembersMove |
| Called by | 0x450ccc ComputerTaskForceSuicideAction; 0x450d1b ComputerTaskForceAttackAndGhostsAction |
| Data | none |
| Tests | T3-0x4505c0-01 |

## What it does

Strike (spec F33.15 .326108): with no destination it does nothing; when every non-ship member can reach the destination directly (0x41e24f) and the strike lock 0x57e4a8 is -1, it commits the task force (+0x18 = 1), moves every member with route flag 0 (0x41c4b0) and takes the lock for its player when computers ally against humans or the enemy (0 or more) has at least the victory target less 2 finished City Centers; otherwise it moves every member with the caller's route flag.

## How it is used

Called by the Suicide action 0x450ccc (route flag 0) and the Attack and Ghosts action 0x450d1b (three sites, its route flag: 1 Attack, 0 Ghosts).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                               ; 0x4505c0-0x4505c3
ptr task_force = ptr[ebp + 8]     # task-force record, 0x84 bytes   ; 0x4505c4
if u32[task_force + 0x10] destination == 0, return     # no destination: nothing moves ; 0x4505c7-0x4505cb
if ComputerTaskForceNonShipMembersReachDestinationCheck 0x41e24f(task_force) != 0 and sx8(i8[0x57e4a8]) strike_lock + 1 == 0     # every non-ship member can reach the destination and no computer holds the lock (-1) ; 0x4505cd-0x4505df
    u32[task_force + 0x18] committed = 1                             ; 0x4505e1
    ComputerTaskForceMembersMove 0x41c4b0(task_force, 0, 0)     # route flag 0 whatever the caller passed, every member ; 0x4505e8-0x4505ed
    if (u8[0x47fb5c] computer_flags & 0x40) == 0     # computers do not ally against humans ; 0x4505f2-0x4505f9
        if sx16(i16[task_force + 0x8]) enemy < 0 (signed), return     # no enemy: the lock is not taken ; 0x4505fb-0x450600
        if i32[0x57e854 + 4 * sx16(i16[task_force + 0x8])] city_center_count < i32[0x57e870] city_center_victory_target - 2 (signed), return     # the enemy is not within 2 City Centers of winning ; 0x450602-0x450618
    end
    u8[0x57e4a8] strike_lock = u8[task_force + 0xa] own_player     # the task force's player takes the lock ; 0x45061a-0x45061d
    return                                                           ; 0x450622
end
ComputerTaskForceMembersMove 0x41c4b0(task_force, i32[ebp + 0xc] route_flag, 0)     # not striking: just move every member ; 0x450624-0x45062a
frame pop ebx; pop ebp; ret 8                                        ; 0x45062f-0x450631
```
