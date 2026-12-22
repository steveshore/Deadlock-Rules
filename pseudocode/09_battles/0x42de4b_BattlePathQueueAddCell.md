# 0x42de4b BattlePathQueueAddCell
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42de4b |
| Name | BattlePathQueueAddCell |
| Range | 0x42de4b-0x42de83 56 sha256:eeaec401226932d6bbe633c722da590c18232804e58fa9966da5fdad86fbf12a |
| System | 9 |
| File | 09_battles/0x42de4b_BattlePathQueueAddCell.md |
| Status | written |
| Build order | 0 |
| Tracker | 988 |
| Rules | F20.2 |
| Arguments | stdcall ret 8; column:u8@[ebp+8] (field column); row:u8@[ebp+0xc] (field row) |
| Returns | none |
| Reads | 0x4d1c74:i32 battle path queue tail (next free slot, 0 to 511) |
| Writes | 0x4d1870-0x4d1c70 battle path queue (512 entries of 2 bytes: + 0 u8 column, + 1 u8 row); 0x4d1c74:i32 battle path queue tail |
| Random | none |
| Calls | none |
| Called by | 0x42ded8 BattlePathCostMapFloodFromTarget |
| Data | none |
| Tests | T3-0x42de4b-01 |

## What it does

Puts a cell (column, row) at the tail of the battle path flood's ring queue of 512 entries and moves the tail on by one, wrapping from 511 to 0. It does not check whether the queue is full: a 512th pending entry makes the tail equal the head, and the queue then reads as empty.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x42de4b-0x42de4c
i32 tail = i32[0x4d1c74]     # battle path queue: next free slot ; 0x42de4e
ptr entry = 0x4d1870 + tail * 2     # battle path queue entry: + 0 column, + 1 row ; 0x42de53-0x42de55
u8[entry] = u8 argument 1     # column                           ; 0x42de5b-0x42de5e
u8[entry + 1] = u8 argument 2     # row                          ; 0x42de60-0x42de63
tail = i32[0x4d1c74]                                             ; 0x42de66
i32[0x4d1c74] = (tail + 1) remainder 512     # signed remainder (and 0x800001ff, then the sign fix-up); no check against the head ; 0x42de6b-0x42de7a
frame pop ebp; ret 8                                             ; 0x42de7f-0x42de80
```
