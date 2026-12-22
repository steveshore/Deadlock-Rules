# 0x419fb8 WarMinisterWarheadTaskForceDestinationNext
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x419fb8 |
| Name | WarMinisterWarheadTaskForceDestinationNext |
| Range | 0x419fb8-0x41a076 190 sha256:96297b1d9a160b89208b08c088d122b0f4ae842392c428d1135afb1c6ddef61f |
| System | 12 |
| File | 12_computer_players/0x419fb8_WarMinisterWarheadTaskForceDestinationNext.md |
| Status | written |
| Build order | 0 |
| Tracker | 615 |
| Rules | F33.15 |
| Arguments | stdcall ret 4; player:i32@[ebp+8] |
| Returns | ptr@eax the destination territory (+0x10) of the next of the player's task forces, from the cursor on, that has a weight above 0, a destination, and a slot that wants a warhead (member 16-bit value -9) or holds a warhead (member unit class 9); 0 when no record is left |
| Reads | 0x4b68e8:ptr task-force cursor by player (7 x 4 bytes); 0x4b6904 task-force records (0x420 bytes per player, 8 records of 0x84 bytes): task force + 0xe (i16 weight), + 0x10 (ptr destination territory), + 0x24 + 2 x slot (i16 member value, 16 slots), + 0x44 + 4 x slot (ptr member unit, 16 slots); unit + 7 (i8 class) |
| Writes | 0x4b68e8:ptr task-force cursor of the player (moved past the record found; set to the player's last record, number 7, when none is left) |
| Random | none |
| Calls | none |
| Called by | 0x41a430 WarMinisterUnitsQueueInBuildings; 0x41b376 WarMinisterWantedBuildingChoose |
| Data | none |
| Tests | T3-0x419fb8-01 |

## What it does

Steps the player's task-force cursor 0x4b68e8[player] through the player's 8 task-force records and returns the destination of the first one with weight above 0, a destination, and a slot that wants or holds a warhead (class 9), leaving the cursor on the next record. When none is left (or the cursor is already past the last record) it puts the cursor on the player's last record (number 7), not the first, and returns 0.

## How it is used

Both callers set the cursor to the player's first record first (0x41aab4 in the War unit orders 0x41a430, 0x41b9b7 in the War score step 0x41b97b) and call it until it returns 0: the Missile Base orders queue a warhead for each destination whose launch territory (0x41a076) is the base's, and the War wish 0x41b376 picks a Missile Base (type 31) for the first destination whose launch territory has none (0x428d62 family 10).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                 ; 0x419fb8-0x419fbc
i32 player = argument 1                                          ; 0x419fbd
ptr cursors = 0x4b68e8     # u32[0x4b68e8 + 4 x player]: the player's task-force cursor ; 0x419fc0
ptr task_forces = 0x4b6904     # task-force records, 0x420 bytes per player, 8 records of 0x84 bytes ; 0x419fc5
ptr end_of_player = player * 0x420 + (task_forces + 0x420)     # first address after the player's 8 records ; 0x419fca-0x419fd6
if end_of_player <= u32[cursors + player * 4] (unsigned)     # the cursor is already past the last record ; 0x419fd8-0x419fdb
    u32[cursors + player * 4] = player * 0x420 + (task_forces + 0x39c)     # the cursor goes back to the player's last record (number 7), not the first ; 0x419fdd-0x419feb
    return 0     # jumps to the frame exit                       ; 0x419fee-0x419ff0
end
while player * 0x420 + (task_forces + 0x420) > u32[cursors + player * 4] (unsigned)     # tested at the end of each pass; the first pass always runs (the test above has passed) ; 0x41a04a-0x41a05b
    ptr record = u32[cursors + player * 4]                       ; 0x419ff2
    if i16[record + 0xe] > 0 (signed)     # weight               ; 0x419ff5-0x419ffa
        record = u32[cursors + player * 4]                       ; 0x419ffc
        if u32[record + 0x10] != 0     # destination territory   ; 0x419fff-0x41a003
            i32 slot = 0                                         ; 0x41a005
            while slot < 16 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41a03e-0x41a041
                record = u32[cursors + player * 4]               ; 0x41a007
                if i16[record + 0x24 + slot * 2] == -9, go to found     # the slot wants a warhead (class 9) ; 0x41a00a-0x41a010
                record = u32[cursors + player * 4]               ; 0x41a012
                if u32[record + 0x44 + slot * 4] != 0     # the slot has a member ; 0x41a015-0x41a01a
                    record = u32[cursors + player * 4]           ; 0x41a01c
                    ptr member = u32[record + 0x44 + slot * 4]   ; 0x41a01f
                    i32 member_class = sx8(i8[member + 7])       ; 0x41a023
                    if member_class == 9, go to found     # the member is a warhead ; 0x41a027-0x41a02a
                end
                slot = slot + 1                                  ; 0x41a03d
            end
        end
    end
    u32[cursors + player * 4] = u32[cursors + player * 4] + 0x84     # next record ; 0x41a043
end
u32[cursors + player * 4] = player * 0x420 + (task_forces + 0x39c)     # no more: the cursor goes back to the player's last record (number 7) ; 0x41a05d-0x41a06b
return 0     # falls through to the frame exit                   ; 0x41a06e
found: ptr destination = u32[u32[cursors + player * 4] + 0x10]     # jumps out of both loops ; 0x41a02c-0x41a02f
u32[cursors + player * 4] = u32[cursors + player * 4] + 0x84     # the next call starts at the next record ; 0x41a032
return destination     # jumps to the frame exit             ; 0x41a039-0x41a03b
frame pop esi; pop ebx; pop ebp; ret 4                           ; 0x41a070-0x41a073
```
