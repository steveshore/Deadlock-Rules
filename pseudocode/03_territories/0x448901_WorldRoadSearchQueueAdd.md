# 0x448901 WorldRoadSearchQueueAdd
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x448901 |
| Name | WorldRoadSearchQueueAdd |
| Range | 0x448901-0x44893e 61 sha256:1460f183a2387d62d69ddc7773269161ee2c48b36b2ee7a9eaef1b777d256d05 |
| System | 3 |
| File | 03_territories/0x448901_WorldRoadSearchQueueAdd.md |
| Status | written |
| Build order | 0 |
| Tracker | 1607 |
| Rules | W4 |
| Arguments | stdcall ret 8; x:i32@[ebp+8] (world cell x, kept as 16 bits); y:i32@[ebp+0xc] (world cell y, kept as 16 bits) |
| Returns | none |
| Reads | 0x5751e4:i32 world road search queue tail (next free slot, 0 to 159) |
| Writes | 0x5751e8-0x575468 world road search queue (160 entries of 4 bytes: + 0 i16 x at 0x5751e8, + 2 i16 y at 0x5751ea); 0x5751e4:i32 queue tail |
| Random | none |
| Calls | none |
| Called by | 0x448a1b WorldRoadDistanceSearch |
| Data | none |
| Tests |  |

## What it does

Puts a cell (x, y) at the tail of the world road search's ring queue of 160 entries and moves the tail on by one, wrapping from 159 to 0. It does not check whether the queue is full: a 161st pending entry makes the tail equal the head, and the queue then reads as empty.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x448901-0x448902
i32 tail = i32[0x5751e4]     # world road search queue: next free slot ; 0x448904
u16[0x5751e8 + tail * 4] = trunc16(argument 1)     # entry x ; 0x448909-0x44890d
tail = i32[0x5751e4]                                             ; 0x448915
u16[0x5751ea + tail * 4] = trunc16(argument 2)     # entry y ; 0x44891a-0x44891e
tail = i32[0x5751e4]                                             ; 0x448926
i32[0x5751e4] = (tail + 1) remainder 160     # signed division, remainder kept; no check against the head ; 0x44892b-0x448934
frame pop ebp; ret 8                                             ; 0x44893a-0x44893b
```
