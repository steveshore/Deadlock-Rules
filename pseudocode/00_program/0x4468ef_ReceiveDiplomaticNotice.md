# 0x4468ef ReceiveDiplomaticNotice
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4468ef |
| Name | ReceiveDiplomaticNotice |
| Range | 0x4468ef-0x446924 53 sha256:5df1690f6b07153157e7c6e714872be97eab0b9b322654147f8198b798513ce0 |
| System | 0 |
| File | 00_program/0x4468ef_ReceiveDiplomaticNotice.md |
| Status | written |
| Build order | 22 |
| Tracker | 1559;109 |
| Rules | Appendix; Diplomacy + F33.15 |
| Arguments | stdcall ret 4; capsule:ptr@[ebp+8] (the received 0x52-byte capsule of command 16) |
| Returns | none (eax as 0x42b204 left it) |
| Reads | capsule+0x10:u16 sender; capsule+0x12:u16 recipients mask (high byte) and notice kind (low byte); capsule+0x14:u16 first value; capsule+0x16:u16 second value |
| Writes | what DiplomacyMessageQueueAdd 0x42b204 writes (one entry of the message ring 0x4bf91c) |
| Random | none |
| Calls | 0x42b204 DiplomacyMessageQueueAdd |
| Called by | 0x44717a ReceivedCommandApply |
| Data | none |
| Tests |  |

## What it does

Applies command 16 on a receiving machine: queues a diplomatic notice (kind -1) with the sender, the recipients mask from the high byte and the notice kind from the low byte of the second 16-bit value, and the two values as zero-extended 16-bit values (the fourth value 0), with DiplomacyMessageQueueAdd 0x42b204.

## How it is used

Called by the command receiver 0x44717a for command 16; the sender is SendDiplomaticNotice 0x446924. It draws nothing itself; the queued notice draws one first-generator number when DiplomacyMessageQueueShowNext 0x42b384 later shows it (DiplomaticNoticeTextBuildAndShow 0x42aff0, mod 3, .343381), as on the sending machine.

## Pseudocode

```
frame push ebp; mov ebp, esp                                       ; 0x4468ef-0x4468f0
ptr capsule = argument 1     # the received 0x52-byte capsule of command 16 ; 0x4468f2
# the seven arguments of 0x42b204 are pushed last first, the reads in between
u32 second_value = zx16(u16[capsule + 0x16])                       ; 0x4468f7
u32 first_value = zx16(u16[capsule + 0x14])                        ; 0x4468fc
u32 notice_kind = u16[capsule + 0x12] & 0xff     # the low byte of the mask-and-kind 16-bit value (the upper bits of edx were 0 from the zx16 before) ; 0x446901-0x446905
u32 recipients_mask = zx16(u16[capsule + 0x12]) >> 8     # the high byte (sar of a zero-extended 16-bit value: no sign) ; 0x44690e-0x446912
u32 sender = zx16(u16[capsule + 0x10])                             ; 0x446916
DiplomacyMessageQueueAdd 0x42b204(sender, recipients_mask, -1, notice_kind, first_value, second_value, 0)     # kind -1 diplomatic notice, queued on this machine; pushed at 0x4468f5 (0), 0x4468fb, 0x446900, 0x44690b, 0x44690c (-1), 0x446915, 0x44691a ; 0x4468f5, 0x4468fb, 0x446900, 0x44690b-0x44690c, 0x446915, 0x44691a-0x44691b
frame pop ebp; ret 4                                               ; 0x446920-0x446921
```
