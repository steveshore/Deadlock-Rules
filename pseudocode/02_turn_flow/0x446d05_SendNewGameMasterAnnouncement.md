# 0x446d05 SendNewGameMasterAnnouncement
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x446d05 |
| Name | SendNewGameMasterAnnouncement |
| Range | 0x446d05-0x446d1d 24 sha256:02f91bfd7daf03d644da0c2ea80f5e375e533c9c94429711ce16636b3921b34f |
| System | 2 |
| File | 02_turn_flow/0x446d05_SendNewGameMasterAnnouncement.md |
| Status | written |
| Build order | 22 |
| Tracker | 1573 |
| Rules | T8 |
| Arguments | cdecl; none |
| Returns | none (eax is left as 0x446945 left it) |
| Reads | 0x4dd920:u32 local player |
| Writes | the command capsule, sent through 0x446945 |
| Random | none |
| Calls | 0x446945 SendCommand |
| Called by | 0x446dd6 NetworkSessionDropPlayer |
| Data | none |
| Tests |  |

## What it does

Sends command 51 (a new game master announces itself) from the local player to every machine through the command sender 0x446945, with the item and both data 16-bit values 0; the receiver is ReceiveNewGameMasterAnnouncement 0x446cf4.

## How it is used

The new host sends it when the old host has dropped (spec T8), from the host-change routine 0x446dd6 at 0x446eff, before it waits for the command 52 answers.

## Pseudocode

```
frame push ebp; mov ebp, esp                                       ; 0x446d05-0x446d06
SendCommand 0x446945(u32[0x4dd920] local player, 0x33, 0, 0, 0)     # sends command 51 (new game master announcement) to every machine; item and both data 16-bit values 0 ; 0x446d08-0x446d16
frame pop ebp; ret     # eax is left as 0x446945 left it           ; 0x446d1b-0x446d1c
```
