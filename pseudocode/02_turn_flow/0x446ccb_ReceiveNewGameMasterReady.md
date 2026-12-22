# 0x446ccb ReceiveNewGameMasterReady
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x446ccb |
| Name | ReceiveNewGameMasterReady |
| Range | 0x446ccb-0x446cdc 17 sha256:4af95371898fb78fd9b61059f2542f66813bc2f5e82e1a50a3d80a4adf102e40 |
| System | 2 |
| File | 02_turn_flow/0x446ccb_ReceiveNewGameMasterReady.md |
| Status | written |
| Build order | 0 |
| Tracker | 1570;105 |
| Rules | T8 |
| Arguments | stdcall ret 4; message:ptr@[ebp+8] (the received command 3 message, not read) |
| Returns | none |
| Reads | none |
| Writes | 0x480130:u32 host-change command 3 received (set to 1) |
| Random | none |
| Calls | none |
| Called by | 0x44717a ReceivedCommandApply |
| Data | none |
| Tests |  |

## What it does

Command 3 receiver: notes that the new game master has heard from every other human and is ready (0x480130 = 1), which the other computers wait for after a host change.

## How it is used

Run by the network command dispatcher 0x44717a for command 3; the sender is 0x446cdc, the host change 0x446dd6 waits for the flag.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x446ccb-0x446ccc
# the message argument is not read
u32[0x480130] new_game_master_ready_received = 1                 ; 0x446cce
frame pop ebp; ret 4                                             ; 0x446cd8-0x446cd9
```
