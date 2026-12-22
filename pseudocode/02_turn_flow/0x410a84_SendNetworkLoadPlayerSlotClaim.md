# 0x410a84 SendNetworkLoadPlayerSlotClaim
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x410a84 |
| Name | SendNetworkLoadPlayerSlotClaim |
| Range | 0x410a84-0x410aa8 36 sha256:226c637e8076b6a70e71db683afaa9110a66673ba9105fc0321c4af7efd05ba3 |
| System | 2 |
| File | 02_turn_flow/0x410a84_SendNetworkLoadPlayerSlotClaim.md |
| Status | written |
| Build order | 22 |
| Tracker | 434 |
| Rules | T8 |
| Arguments | stdcall ret 4; player:i32@[ebp+8] (the slot to claim; the one caller passes the local player) |
| Returns | none (eax is left from the last call) |
| Reads | 0x4dd920:u32 local player |
| Writes | none |
| Random | none |
| Calls | 0x446945 SendCommand; 0x410a4a NetworkLoadPlayerSlotMakeHuman |
| Called by | 0x410565 NetworkLoadSavedGameAndClaimColony |
| Data | none |
| Tests |  |

## What it does

Sends command 59 from the local player with the slot number (0x446945, which sends only in a network game) and makes the slot a local human on this machine as well (0x410a4a: type 1, player + 8 cleared).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                             ; 0x410a84-0x410a87
i32 player = argument 1     # the slot to claim (the caller passes the local player) ; 0x410a88
SendCommand 0x446945(u32[0x4dd920], 0x3b, player, 0, 0)     # sends command 59 from the local player: the slot number; the receiver 0x410a70 reads it from command + 0x12 ; 0x410a8b-0x410a98
NetworkLoadPlayerSlotMakeHuman 0x410a4a(player)     # the same on this machine: type 1, player + 8 cleared ; 0x410a9d-0x410a9e
frame pop ebx; pop ebp; ret 4                                      ; 0x410aa3-0x410aa5
```
