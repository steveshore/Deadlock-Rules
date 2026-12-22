# 0x445617 SendCustomChatText
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x445617 |
| Name | SendCustomChatText |
| Range | 0x445617-0x44562e 23 sha256:348060a8c9742155937ac1a4d089caf36e87cc70ecf46ecbf12620177d199dcb |
| System | 0 |
| File | 00_program/0x445617_SendCustomChatText.md |
| Status | written |
| Build order | 22 |
| Tracker | 1498 |
| Rules | Appendix + F33.15 |
| Arguments | stdcall ret 0xc; sender:u32@[ebp+8] (player number); recipients_mask:u32@[ebp+0xc] (bit per player, sent as its low 16 bits); text:ptr@[ebp+0x10] (the zero-ended copy of the chat text; at most 59 bytes are sent) |
| Returns | none (eax as 0x4469f6 left it) |
| Reads | none |
| Writes | the command 15 capsule through SendCommandWithText 0x4469f6 |
| Random | none |
| Calls | 0x4469f6 SendCommandWithText |
| Called by | 0x42b204 DiplomacyMessageQueueAdd |
| Data | none |
| Tests |  |

## What it does

Sends command 15, a custom chat text (sender, recipients mask and up to 59 bytes of the text), to the other machines through SendCommandWithText 0x4469f6.

## How it is used

Called only by DiplomacyMessageQueueAdd 0x42b204 (0x42b326) for a kind -2 message of the local player, with the text copy it has just made (not called when the copy could not be allocated). The receiver is ReceiveCustomChatText 0x4455f2. Draw order: it draws nothing; its only path to a draw is the wait loop of SendCommandWithText 0x4469f6, which applies one received capsule per pass through the command receiver 0x44717a, so the draws are those of whatever received command is applied there (see the Random and How it is used cells of the Receive... routines), in the order the capsules arrived.

## Pseudocode

```
frame push ebp; mov ebp, esp                                       ; 0x445617-0x445618
SendCommandWithText 0x4469f6(argument 1 sender, 0xf, argument 2 recipients_mask, argument 3 text)     # command 15: sender and mask as 16-bit values, at most 59 bytes of the text ; 0x44561a-0x445625
frame pop ebp; ret 0xc     # eax is left as 0x4469f6 left it; the caller does not read it ; 0x44562a-0x44562b
```
