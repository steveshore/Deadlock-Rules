# 0x44893e WorldRoadSearchQueueTake
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44893e |
| Name | WorldRoadSearchQueueTake |
| Range | 0x44893e-0x448993 85 sha256:01cb3f6f9ce079a66144693bc4561fc4ea06b7a3a00f345233e118c06828ce6a |
| System | 3 |
| File | 03_territories/0x44893e_WorldRoadSearchQueueTake.md |
| Status | written |
| Build order | 0 |
| Tracker | 1608 |
| Rules | W4 |
| Arguments | stdcall ret 8; x_out:ptr@[ebp+8] (32-bit place for the cell x); y_out:ptr@[ebp+0xc] (32-bit place for the cell y) |
| Returns | i32@eax 1 when a cell was taken, 0 when the queue is empty |
| Reads | 0x5751e0:i32 world road search queue head (next entry to take, 0 to 159); 0x5751e4:i32 queue tail; 0x5751e8:i16 queue entry x, 0x5751ea:i16 queue entry y (queue 0x5751e8-0x575468, 160 entries of 4 bytes) |
| Writes | 0x5751e0:i32 queue head; x_out (i32, the entry's x sign-extended); y_out (i32, the entry's y sign-extended) |
| Random | none |
| Calls | none |
| Called by | 0x448a1b WorldRoadDistanceSearch |
| Data | none |
| Tests |  |

## What it does

Takes the cell at the head of the world road search's ring queue (written by 0x448901), stores its x and y, sign-extended, through the two pointers, moves the head on by one (wrapping from 159 to 0) and returns 1; returns 0 and writes nothing when head equals tail.

## How it is used

0x448a1b passes the addresses of its own first two arguments, so the taken cell replaces its start cell.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x44893e-0x44893f
i32 head = i32[0x5751e0]     # world road search queue: next entry to take ; 0x448941
if head == i32[0x5751e4]     # queue empty ; 0x448946-0x44894c
    return 0                                                     ; 0x44894e-0x448950
end
head = i32[0x5751e0]                                             ; 0x448952
i32[argument 1] = sx16(i16[0x5751e8 + head * 4])     # x ; 0x448957-0x448962
head = i32[0x5751e0]                                             ; 0x448964
i32[argument 2] = sx16(i16[0x5751ea + head * 4])     # y ; 0x448969-0x448974
head = i32[0x5751e0]                                             ; 0x448976
i32[0x5751e0] = (head + 1) remainder 160     # signed division, remainder kept ; 0x44897b-0x448984
return 1                                                         ; 0x44898a
frame pop ebp; ret 8                                             ; 0x44898f-0x448990
```
