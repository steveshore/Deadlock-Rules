# 0x446cf4 ReceiveNewGameMasterAnnouncement
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x446cf4 |
| Name | ReceiveNewGameMasterAnnouncement |
| Range | 0x446cf4-0x446d05 17 sha256:ab0f80bdae20d6abbe6c1cb3ed2efdcfd0b4ae7e1f140b10c0272fa6795e12e6 |
| System | 2 |
| File | 02_turn_flow/0x446cf4_ReceiveNewGameMasterAnnouncement.md |
| Status | written |
| Build order | 0 |
| Tracker | 1572;140 |
| Rules | T8 |
| Arguments | stdcall ret 4; message:ptr@[ebp+8] (the received command 51 message, not read) |
| Returns | none |
| Reads | none |
| Writes | 0x48012c:u32 host-change command 51 received (set to 1) |
| Random | none |
| Calls | none |
| Called by | 0x44717a ReceivedCommandApply |
| Data | none |
| Tests |  |

## What it does

Command 51 receiver: notes that the new game master has announced itself (0x48012c = 1), which each other human waits for before it switches to the new host and answers with command 52.

## How it is used

Run by the network command dispatcher 0x44717a for command 51; the sender is 0x446d05, the host change 0x446dd6 waits for the flag.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x446cf4-0x446cf5
# the message argument is not read
u32[0x48012c] new_game_master_announcement_received = 1          ; 0x446cf7
frame pop ebp; ret 4                                             ; 0x446d01-0x446d02
```
