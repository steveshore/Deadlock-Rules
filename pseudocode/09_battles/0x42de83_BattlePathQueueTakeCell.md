# 0x42de83 BattlePathQueueTakeCell
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42de83 |
| Name | BattlePathQueueTakeCell |
| Range | 0x42de83-0x42ded8 85 sha256:e974bd164bce8f13110c5d2ae137f8124fb65bd4d4cc2c33fb836015ae371a37 |
| System | 9 |
| File | 09_battles/0x42de83_BattlePathQueueTakeCell.md |
| Status | written |
| Build order | 0 |
| Tracker | 989 |
| Rules | F20.2 |
| Arguments | stdcall ret 8; column_out:ptr@[ebp+8] (32-bit number that receives the column); row_out:ptr@[ebp+0xc] (32-bit number that receives the row) |
| Returns | i32@eax 1 when a cell was taken, 0 when the queue is empty |
| Reads | 0x4d1c70:i32 battle path queue head (next entry to take, 0 to 511); 0x4d1c74:i32 battle path queue tail; 0x4d1870-0x4d1c70 battle path queue (512 entries of 2 bytes: + 0 u8 column, + 1 u8 row) |
| Writes | 0x4d1c70:i32 battle path queue head; [column_out], [row_out] (32-bit, zero-extended) |
| Random | none |
| Calls | none |
| Called by | 0x42ded8 BattlePathCostMapFloodFromTarget |
| Data | none |
| Tests | T3-0x42de83-01 |

## What it does

Takes the cell at the head of the battle path flood's ring queue: when the head equals the tail it returns 0; otherwise it stores the entry's column and row (zero-extended to 32 bits) through the two pointers, moves the head on by one, wrapping from 511 to 0, and returns 1.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x42de83-0x42de84
i32 head = i32[0x4d1c70]     # battle path queue: next entry to take ; 0x42de86
if head == i32[0x4d1c74]     # queue empty                       ; 0x42de8b-0x42de91
    return 0                                                     ; 0x42de93-0x42de95
end
head = i32[0x4d1c70]                                             ; 0x42de97
ptr entry = 0x4d1870 + head * 2                                  ; 0x42de9c-0x42de9e
i32[argument 1] = zx8(u8[entry])     # column                    ; 0x42dea4-0x42deab
i32[argument 2] = zx8(u8[entry + 1])     # row                   ; 0x42dead-0x42deb4
head = i32[0x4d1c70]                                             ; 0x42deb6
i32[0x4d1c70] = (head + 1) remainder 512     # signed remainder (and 0x800001ff, then the sign fix-up) ; 0x42debb-0x42deca
return 1                                                         ; 0x42decf
frame pop ebp; ret 8                                             ; 0x42ded4-0x42ded5
```
