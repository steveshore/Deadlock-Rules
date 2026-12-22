# 0x446924 SendDiplomaticNotice
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x446924 |
| Name | SendDiplomaticNotice |
| Range | 0x446924-0x446945 33 sha256:69dc83920b8e38b0fe5be644b8270155664da6f434a95b650e6462d4093adde3 |
| System | 0 |
| File | 00_program/0x446924_SendDiplomaticNotice.md |
| Status | written |
| Build order | 22 |
| Tracker | 1560 |
| Rules | Appendix + F33.15 |
| Arguments | stdcall ret 0x14; sender:u32@[ebp+8] (player number); recipients_mask:u32@[ebp+0xc] (bit per player; only bits 0 to 7 survive); notice_kind:u32@[ebp+0x10] (0 to 8); first_value:u32@[ebp+0x14]; second_value:u32@[ebp+0x18] (the notice's two values; each sent as its low 16 bits) |
| Returns | none (eax as 0x446945 left it) |
| Reads | none |
| Writes | the command 16 capsule through 0x446945 |
| Random | none |
| Calls | 0x446945 SendCommand |
| Called by | 0x42b204 DiplomacyMessageQueueAdd |
| Data | none |
| Tests |  |

## What it does

Sends command 16, a diplomatic notice, to the other machines through the command sender 0x446945: the sender, one 16-bit value holding the recipients mask shifted up 8 bits OR the notice kind (only its low 16 bits are sent), and the notice's two values.

## How it is used

Called only by DiplomacyMessageQueueAdd 0x42b204 (0x42b2c6) for a kind -1 message (a computer player's notice, passed on by the host); the queued message's fourth value is not sent. The receiver is ReceiveDiplomaticNotice 0x4468ef. Draw order: it draws nothing; its only path to a draw is through the command sender: it draws nothing itself; the only way it reaches a random draw is NetworkCapsuleQueueApplyNext 0x446b9e in the wait loop of the command sender, which applies one received capsule per pass through the command receiver 0x44717a, so the draws are those of whatever received command is applied there (see the Random and How it is used cells of the Receive... routines), in the order the capsules arrived.

## Pseudocode

```
frame push ebp; mov ebp, esp                                       ; 0x446924-0x446925
u32 mask_and_kind = (argument 2 recipients_mask << 8 (wraps)) | argument 3 notice_kind     # no masking: the capsule keeps only the low 16 bits, so mask bits 0 to 7 in the high byte, and a notice kind above 255 would spill into the mask byte ; 0x44692d-0x446933
SendCommand 0x446945(argument 1 sender, 0x10, mask_and_kind, argument 4 first_value, argument 5 second_value)     # command 16; pushed from 0x446927 (argument 5), 0x44692a (argument 4), 0x446936, 0x446937, 0x446939 ; 0x446927-0x44692a, 0x446936-0x44693c
frame pop ebp; ret 0x14     # eax is left as 0x446945 left it; the caller does not read it ; 0x446941-0x446942
```
