# 0x4455f2 ReceiveCustomChatText
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4455f2 |
| Name | ReceiveCustomChatText |
| Range | 0x4455f2-0x445617 37 sha256:40d977d861f3854e3a4154ae53686cf7628fb1dc766b30af15f5cc5a2b209df2 |
| System | 0 |
| File | 00_program/0x4455f2_ReceiveCustomChatText.md |
| Status | written |
| Build order | 22 |
| Tracker | 1497;108 |
| Rules | Appendix; Diplomacy + F33.15 |
| Arguments | stdcall ret 4; capsule:ptr@[ebp+8] (the received 0x52-byte capsule of command 15) |
| Returns | none (eax as 0x42b204 left it) |
| Reads | capsule+0x10:u16 sender; capsule+0x12:u16 recipients mask; capsule+0x14:text (59 bytes, ended by the 0 byte at + 0x4f; copied by 0x42b204) |
| Writes | what DiplomacyMessageQueueAdd 0x42b204 writes (one entry of the message ring 0x4bf91c and a new copy of the text) |
| Random | none |
| Calls | 0x42b204 DiplomacyMessageQueueAdd |
| Called by | 0x44717a ReceivedCommandApply |
| Data | none |
| Tests |  |

## What it does

Applies command 15 on a receiving machine: queues the custom chat text (kind -2) from the sender to the recipients mask (zero-extended 16-bit values) with DiplomacyMessageQueueAdd 0x42b204, which copies the text out of the capsule before it returns.

## How it is used

Called by the command receiver 0x44717a for command 15; the sender is SendCustomChatText 0x445617. It draws nothing and calls nothing that draws; the entry is shown later by DiplomacyMessageQueueShowNext 0x42b384 in the custom message box (DiplomacyTextMessageShow 0x42aefc, Random none).

## Pseudocode

```
frame push ebp; mov ebp, esp                                       ; 0x4455f2-0x4455f3
ptr capsule = argument 1     # the received 0x52-byte capsule of command 15 ; 0x4455f5
u32 sender = zx16(u16[capsule + 0x10])                             ; 0x4455f8
u32 recipients_mask = zx16(u16[capsule + 0x12])                    ; 0x4455fc
ptr text = capsule + 0x14     # the text in the capsule itself (59 bytes, ended by the 0 byte at + 0x4f) ; 0x445600
DiplomacyMessageQueueAdd 0x42b204(sender, recipients_mask, -2, text, 0, 0, 0)     # kind -2 custom chat text; 0x42b204 copies the text before it returns ; 0x445603-0x44560e
frame pop ebp; ret 4                                               ; 0x445613-0x445614
```
