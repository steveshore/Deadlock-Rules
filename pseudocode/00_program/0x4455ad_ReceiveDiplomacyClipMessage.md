# 0x4455ad ReceiveDiplomacyClipMessage
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4455ad |
| Name | ReceiveDiplomacyClipMessage |
| Range | 0x4455ad-0x4455d8 43 sha256:51d5212a4f6e1846b015381f0f45327e297fcdcafb9f7f47da3c423445b1dbd9 |
| System | 0 |
| File | 00_program/0x4455ad_ReceiveDiplomacyClipMessage.md |
| Status | written |
| Build order | 22 |
| Tracker | 1495;107 |
| Rules | Appendix; Diplomacy + F33.15 |
| Arguments | stdcall ret 4; capsule:ptr@[ebp+8] (the received 0x52-byte capsule of command 14) |
| Returns | none (eax as 0x42b204 left it) |
| Reads | capsule+0x10:u16 sender; capsule+0x12:u16 recipients mask; capsule+0x14:u16 situation; capsule+0x16:u16 clip |
| Writes | what DiplomacyMessageQueueAdd 0x42b204 writes (one entry of the message ring 0x4bf91c) |
| Random | none |
| Calls | 0x42b204 DiplomacyMessageQueueAdd |
| Called by | 0x44717a ReceivedCommandApply |
| Data | none |
| Tests |  |

## What it does

Applies command 14 on a receiving machine: queues the diplomacy clip message (sender, recipients mask, situation and clip, each a zero-extended 16-bit value, the other three values 0) in this machine's diplomacy message ring with DiplomacyMessageQueueAdd 0x42b204.

## How it is used

Called by the command receiver 0x44717a for command 14; the sender is SendDiplomacyClipMessage 0x4455d8. It draws nothing and calls nothing that draws; draws come only when DiplomacyMessageQueueShowNext 0x42b384 later shows the entry through VideoDiplomacyClipShow 0x42ad8b: when the clip pop-up does not open, the custom message box's advisor clip is one first-generator draw (0x42acb7, .490157).

## Pseudocode

```
frame push ebp; mov ebp, esp; push esi                             ; 0x4455ad-0x4455b0
ptr capsule = argument 1     # the received 0x52-byte capsule of command 14 ; 0x4455b1
u32 sender = zx16(u16[capsule + 0x10])                             ; 0x4455b4
u32 recipients_mask = zx16(u16[capsule + 0x12])                    ; 0x4455b8
u32 situation = zx16(u16[capsule + 0x14])     # the message kind, read unsigned ; 0x4455bc
u32 clip = zx16(u16[capsule + 0x16])                               ; 0x4455c0
DiplomacyMessageQueueAdd 0x42b204(sender, recipients_mask, situation, clip, 0, 0, 0)     # queued on this machine; values 2 to 4 are 0 ; 0x4455c4-0x4455ce
frame pop esi; pop ebp; ret 4                                      ; 0x4455d3-0x4455d5
```
