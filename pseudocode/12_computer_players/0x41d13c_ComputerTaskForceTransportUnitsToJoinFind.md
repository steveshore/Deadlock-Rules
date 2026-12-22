# 0x41d13c ComputerTaskForceTransportUnitsToJoinFind
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41d13c |
| Name | ComputerTaskForceTransportUnitsToJoinFind |
| Range | 0x41d13c-0x41d1d3 151 sha256:442ef94158d9204d302b593c4887f58b30799bf6824f6e76bcc918adabcc22b6 |
| System | 12 |
| File | 12_computer_players/0x41d13c_ComputerTaskForceTransportUnitsToJoinFind.md |
| Status | written |
| Build order | 1 |
| Tracker | 656 |
| Rules | F33.15 |
| Arguments | stdcall ret 8; player:i32@[ebp+8] (player number, the task force's owner + 0xa); destination:ptr@[ebp+0xc] (territory record, the destination + 0x10 of the task force being filled) |
| Returns | ptr@eax the player's first task-force record (index 0 to 7) of kind 5 Transport Units whose target continent is the destination's continent, whose state is below 2 and that has fewer than 4 slots in use; 0 when there is none |
| Reads | 0x4b6904:task-force records, 7 players x 8 records of 0x84 bytes, record i of player p at 0x4b6904 + 0x420 x p + 0x84 x i (the address is used as a number); task_force+0x0:u32 kind; task_force+0x14:u32 target continent; task_force+0x18:i32 state; destination+0x22:i8 continent number |
| Writes | none |
| Random | none |
| Calls | 0x41d976 ComputerTaskForceFourOrMoreSlotsInUseCheck |
| Called by | 0x41c2f8 ComputerTaskForceFill |
| Data | none |
| Tests |  |

## What it does

Finds the Transport Units task force (kind 5) a unit should join to reach the destination's continent: the player's first record, index 0 to 7, of kind 5 whose target continent (+0x14) equals the destination territory's continent (+0x22), whose state (+0x18) is below 2 (signed) and that has fewer than 4 slots in use (0x41d976); 0 when none qualifies.

## How it is used

The task-force fill 0x41c2f8 calls it for an Attack, Defend or Ghosts task force (kinds 3, 11, 9) whose unit lies on another continent within two steps of the destination's; the unit is then added to the task force found (0x41c110), and with none a new Transport Units task force may be made (0x41d1d3, spec .321107).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x41d13c-0x41d141
i32 player = argument 1                                          ; 0x41d142
ptr task_forces = 0x4b6904     # task-force records: 0x420 bytes per player, 8 records of 0x84 bytes ; 0x41d145
i32 index = 0                                                    ; 0x41d14a
while index < 8 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41d1c5-0x41d1c8
    i32 index_words = (index << 5) + index     # index x 33 (wraps); x 4 below gives index x 0x84 ; 0x41d14c-0x41d151
    ptr player_records = task_forces + player * 0x84 * 8     # player x 0x420 (imul lower 32 bits kept) ; 0x41d153-0x41d159
    if u32[player_records + index_words * 4] == 5     # record + 0 kind: 5 Transport Units ; 0x41d15c-0x41d160
        index_words = (index << 5) + index                       ; 0x41d162-0x41d167
        player_records = task_forces + player * 0x84 * 8 + 0x14  ; 0x41d169-0x41d16f
        i32 target_continent = u32[player_records + index_words * 4]     # record + 0x14 target continent ; 0x41d173
        ptr destination = argument 2                             ; 0x41d176
        i32 destination_continent = sx8(i8[destination + 0x22])     # the destination territory's continent number ; 0x41d179
        if target_continent == destination_continent             ; 0x41d17d-0x41d17f
            index_words = (index << 5) + index                   ; 0x41d181-0x41d186
            player_records = task_forces + player * 0x84 * 8 + 0x18     ; 0x41d188-0x41d18e
            if i32[player_records + index_words * 4] < 2 (signed)     # record + 0x18 state ; 0x41d192-0x41d196
                ptr record = task_forces + player * 0x420 + index * 0x84     # imul lower 32 bits kept ; 0x41d198-0x41d1a6
                if ComputerTaskForceFourOrMoreSlotsInUseCheck 0x41d976(record) == 0     # fewer than 4 slots in use ; 0x41d1a8-0x41d1b0
                    return task_forces + player * 0x420 + index * 0x84     # the record, computed again; jumps to the frame exit ; 0x41d1b2-0x41d1c2
                end
            end
        end
    end
    index = index + 1                                            ; 0x41d1c4
end
return 0     # no Transport Units task force to join             ; 0x41d1ca
frame pop edi; pop esi; pop ebx; pop ebp; ret 8                  ; 0x41d1cc-0x41d1d0
```
