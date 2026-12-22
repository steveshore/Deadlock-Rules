# 0x410a4a NetworkLoadPlayerSlotMakeHuman
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x410a4a |
| Name | NetworkLoadPlayerSlotMakeHuman |
| Range | 0x410a4a-0x410a70 38 sha256:566a4a9c061ce7021eabf218cdc1c99d1ddd5fbdf26e12a78325f14de346eb56 |
| System | 2 |
| File | 02_turn_flow/0x410a4a_NetworkLoadPlayerSlotMakeHuman.md |
| Status | written |
| Build order | 0 |
| Tracker | 432 |
| Rules | T8 |
| Arguments | stdcall ret 4; player:i32@[ebp+8] (player number 0 to 6) |
| Returns | none |
| Reads | none |
| Writes | 0x4ed50d:u8 player records + 1 player type (0x25e-byte records from 0x4ed50c; set to 1 human); 0x4ed514:u8 player records + 8 turn done (set to 0) |
| Random | none |
| Calls | none |
| Called by | 0x410a70 ReceiveNetworkLoadPlayerSlotClaim; 0x410a84 SendNetworkLoadPlayerSlotClaim |
| Data | none |
| Tests |  |

## What it does

Hands a saved colony back to a human after a network load: sets the player's type to 1 (human) and clears its turn-done mark.

## How it is used

Called by the local claim 0x410a84 (which first sends command 59) and by the command 59 receiver 0x410a70 (player number from message 16-bit value + 0x12), so every computer sets the same slot to type 1.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x410a4a-0x410a4b
i32 player = argument 1     # player number 0 to 6               ; 0x410a4d
u8[0x4ed50d + player * 0x25e] = 1     # player record + 1 player type: 1 human ; 0x410a50-0x410a56
u8[0x4ed514 + player * 0x25e] = 0     # player record + 8 turn done: not done ; 0x410a5e-0x410a64
frame pop ebp; ret 4                                             ; 0x410a6c-0x410a6d
```
