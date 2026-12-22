# 0x430a58 PointerPictureIsHeld
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x430a58 |
| Name | PointerPictureIsHeld |
| Range | 0x430a58-0x430a66 14 sha256:e1f6500ec340d63bb2d716a4df5171cbfd253d4fddaa5abcfd3f10fea43a42dd |
| System | 13 |
| File | 13_interface/0x430a58_PointerPictureIsHeld.md |
| Status | written |
| Build order | 0 |
| Tracker | 1043 |
| Rules |  |
| Arguments | cdecl, no arguments read |
| Returns | i32@eax 1 when a picture is on the pointer, else 0 |
| Reads | 0x4d1e28:ptr pointer picture record + 8 picture |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x425762 MapAreaEdgeScrollWhileDragging; 0x4257c9 MapAreaWindowTimerStep; 0x425a5b MapAreaPointerLeftButtonDown; 0x42b384 DiplomacyMessageQueueShowNext |
| Data | none |
| Tests |  |

## What it does

Returns 1 when a picked-up picture is on the pointer, else 0.

## How it is used

Edge scrolling 0x425762, the timer path 0x4257c9, the map press 0x425a5b and the message queue DiplomacyMessageQueueShowNext 0x42b384 test it.

## Pseudocode

```
return 1 when ptr[0x4d1e28] picture != 0, else 0     # setne, then and 1: the whole of eax is 0 or 1 ; 0x430a58-0x430a62
frame ret                                                        ; 0x430a65
```
