# 0x446cdc SendNewGameMasterReady
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x446cdc |
| Name | SendNewGameMasterReady |
| Range | 0x446cdc-0x446cf4 24 sha256:c8b98643b1ab8b2f8baf683865725c29798644e6022c68a6c3ced8147a846d77 |
| System | 2 |
| File | 02_turn_flow/0x446cdc_SendNewGameMasterReady.md |
| Status | written |
| Build order | 22 |
| Tracker | 1571 |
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

Sends command 3 (the new game master is ready) from the local player to every machine through the command sender 0x446945, with the item and both data 16-bit values 0; the receiver is ReceiveNewGameMasterReady 0x446ccb.

## How it is used

The new host sends it once every other human has answered with command 52 (spec T8), from the host-change routine 0x446dd6 at 0x446fb6.

## Pseudocode

```
frame push ebp; mov ebp, esp                                       ; 0x446cdc-0x446cdd
SendCommand 0x446945(u32[0x4dd920] local player, 3, 0, 0, 0)     # sends command 3 (new game master ready) to every machine; item and both data 16-bit values 0 ; 0x446cdf-0x446ced
frame pop ebp; ret     # eax is left as 0x446945 left it           ; 0x446cf2-0x446cf3
```
