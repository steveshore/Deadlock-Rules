# 0x410a70 ReceiveNetworkLoadPlayerSlotClaim
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x410a70 |
| Name | ReceiveNetworkLoadPlayerSlotClaim |
| Range | 0x410a70-0x410a84 20 sha256:bf436fd48a5d4fd0eb9b3f3ae9f6c9526e1fd08b74fecc3beadfce29b359c342 |
| System | 2 |
| File | 02_turn_flow/0x410a70_ReceiveNetworkLoadPlayerSlotClaim.md |
| Status | written |
| Build order | 1 |
| Tracker | 433;148 |
| Rules | T8 |
| Arguments | stdcall ret 4; message:ptr@[ebp+8] (the received command 59 message) |
| Returns | none |
| Reads | message + 0x12 (u16 player number 0 to 6 of the claimed slot) |
| Writes | none |
| Random | none |
| Calls | 0x410a4a NetworkLoadPlayerSlotMakeHuman |
| Called by | 0x44717a ReceivedCommandApply |
| Data | none |
| Tests |  |

## What it does

Command 59 receiver: hands the saved colony in the slot named by the message 16-bit value + 0x12 back to a human (0x410a4a: player type 1, turn not done), as the claiming computer itself did.

## How it is used

Run by the network command dispatcher 0x44717a for command 59; the sender is 0x410a84, which sends command 59 from the local player and then calls 0x410a4a itself, so every computer marks the same slot.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x410a70-0x410a71
ptr message = argument 1     # the received command 59 message   ; 0x410a73
i32 player = zx16(u16[message + 0x12])     # player number 0 to 6 of the slot being claimed ; 0x410a76
NetworkLoadPlayerSlotMakeHuman 0x410a4a(player)     # player type 1 (human), turn not done ; 0x410a7a-0x410a7b
frame pop ebp; ret 4                                             ; 0x410a80-0x410a81
```
