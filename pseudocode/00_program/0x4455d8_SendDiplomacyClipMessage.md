# 0x4455d8 SendDiplomacyClipMessage
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4455d8 |
| Name | SendDiplomacyClipMessage |
| Range | 0x4455d8-0x4455f2 26 sha256:62a367f549826409b55f55759e7f260147739fd307a01b3574516a4fcb5a59c7 |
| System | 0 |
| File | 00_program/0x4455d8_SendDiplomacyClipMessage.md |
| Status | written |
| Build order | 22 |
| Tracker | 1496 |
| Rules | Appendix + F33.15 |
| Arguments | stdcall ret 0x10; sender:u32@[ebp+8] (player number); recipients_mask:u32@[ebp+0xc] (bit per player); situation:u32@[ebp+0x10] (the message kind, a diplomacy clip situation, 0 or more); clip:u32@[ebp+0x14] (the clip number); each sent as its low 16 bits |
| Returns | none (eax as 0x446945 left it) |
| Reads | none |
| Writes | the command 14 capsule through 0x446945 |
| Random | none |
| Calls | 0x446945 SendCommand |
| Called by | 0x42b204 DiplomacyMessageQueueAdd |
| Data | none |
| Tests |  |

## What it does

Sends command 14, a diplomacy clip message (sender, recipients mask, situation and clip), to the other machines through the command sender 0x446945.

## How it is used

Called only by DiplomacyMessageQueueAdd 0x42b204 (0x42b344) for a message of any kind other than -1 and -2 when the message is the local player's, or the host's passing on of a computer's; the values 2 to 4 of the queued message are not sent. The receiver is ReceiveDiplomacyClipMessage 0x4455ad. Draw order: it draws nothing; its only path to a draw is through the command sender: it draws nothing itself; the only way it reaches a random draw is NetworkCapsuleQueueApplyNext 0x446b9e in the wait loop of the command sender, which applies one received capsule per pass through the command receiver 0x44717a, so the draws are those of whatever received command is applied there (see the Random and How it is used cells of the Receive... routines), in the order the capsules arrived.

## Pseudocode

```
frame push ebp; mov ebp, esp                                       ; 0x4455d8-0x4455d9
SendCommand 0x446945(argument 1 sender, 0xe, argument 2 recipients_mask, argument 3 situation, argument 4 clip)     # command 14; each 16-bit value goes into the capsule as its low 16 bits ; 0x4455db-0x4455e9
frame pop ebp; ret 0x10     # eax is left as 0x446945 left it; the caller does not read it ; 0x4455ee-0x4455ef
```
