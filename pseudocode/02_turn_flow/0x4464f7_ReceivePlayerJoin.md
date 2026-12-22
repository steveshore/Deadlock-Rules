# 0x4464f7 ReceivePlayerJoin
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4464f7 |
| Name | ReceivePlayerJoin |
| Range | 0x4464f7-0x44653c 69 sha256:3f04b8584ac3077c390c58917ac57f7954dfe789bb45299324e7d5b3cce4afb9 |
| System | 2 |
| File | 02_turn_flow/0x4464f7_ReceivePlayerJoin.md |
| Status | written |
| Build order | 0 |
| Tracker | 1550;149 |
| Rules | T8 |
| Arguments | stdcall ret 4; message:ptr@[ebp+8] (the received command 9 message) |
| Returns | none |
| Reads | 0x4dd92c:i32 next free slot for a joining player; 0x47fb48:i32 player count; message + 1 (u8 network number of the joining computer) |
| Writes | 0x4ed510:u16 player record + 4 network number of the slot (player records, 7 of 0x25e bytes from 0x4ed50c); 0x4ed50d:i8 player record + 1 player type, set to 2 (remote human); 0x4dd92c:u32 next free slot for a joining player (plus 1) |
| Random | none |
| Calls | none |
| Called by | 0x44717a ReceivedCommandApply |
| Data | none |
| Tests |  |

## What it does

Command 9 receiver: when the next free slot (0x4dd92c) is below the player count, gives that slot the joining computer's network number from message byte + 1 (stored as a 16-bit number in player record + 4), makes it type 2 (remote human) and moves the counter on; otherwise it does nothing.

## How it is used

Run by the network command dispatcher 0x44717a for command 9, which it handles before its jump table.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x4464f7-0x4464f8
i32 next_free_slot = i32[0x4dd92c]     # next free slot for a joining player ; 0x4464fa
if next_free_slot < i32[0x47fb48] player_count (signed)     # else nothing happens ; 0x4464ff-0x446505
    ptr message = argument 1     # the received command 9 message ; 0x446507
    u32 network_number = zx8(u8[message + 1])                    ; 0x44650a
    u16[0x4ed510 + next_free_slot * 0x25e] = trunc16(network_number)     # player record + 4 network number of the slot ; 0x44650e-0x446518
    i8[0x4ed50d + next_free_slot * 0x25e] = 2     # player record + 1 player type: 2 remote human ; 0x446520-0x44652a
    u32[0x4dd92c] = u32[0x4dd92c] + 1     # the next slot ; 0x446532
end
frame pop ebp; ret 4                                             ; 0x446538-0x446539
```
