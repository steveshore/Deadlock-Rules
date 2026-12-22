# 0x4459e0 SendAllWorkersHome
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4459e0 |
| Name | SendAllWorkersHome |
| Range | 0x4459e0-0x445a07 39 sha256:c9ba636d8f4c94947ec87cd15423b86edfcb913e660b9d4121edf374030d66b2 |
| System | 6 |
| File | 06_buildings/0x4459e0_SendAllWorkersHome.md |
| Status | written |
| Build order | 23 |
| Tracker | 1510 |
| Rules | B14 |
| Arguments | stdcall ret 4; territory:ptr@[ebp+8] (territory record) |
| Returns | none (eax is left as 0x428168 left it) |
| Reads | territory + 0x1a (i16 territory number), + 0x20 (i8 owner) |
| Writes | none (0x428168 writes) |
| Random | none |
| Calls | 0x446945 SendCommand; 0x428168 AllWorkersHomeApply |
| Called by | 0x416c0d ComputerPlayerAllWorkersHomeInColony |
| Data | none |
| Tests |  |

## What it does

Sends command 27, all workers home (spec B14), with the territory's owner and number (0x446945, which sends only in a network game), then applies it on this machine with 0x428168.

## How it is used

Called by 0x416c0d for every territory in a computer colony's list every turn (F33.16). The receiver is 0x4459c0 ReceiveAllWorkersHome.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                           ; 0x4459e0-0x4459e3
ptr territory = argument 1     # territory record                ; 0x4459e4
SendCommand 0x446945(sx8(i8[territory + 0x20]), 0x1b, sx16(i16[territory + 0x1a]), 0, 0)     # sends command 27: owner, territory number ; 0x4459e7-0x4459f7
AllWorkersHomeApply 0x428168(territory)     # then applies it on this machine ; 0x4459fc-0x4459fd
frame pop ebx; pop ebp; ret 4                                    ; 0x445a02-0x445a04
```
