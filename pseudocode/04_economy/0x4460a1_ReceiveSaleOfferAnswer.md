# 0x4460a1 ReceiveSaleOfferAnswer
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4460a1 |
| Name | ReceiveSaleOfferAnswer |
| Range | 0x4460a1-0x4460ba 25 sha256:a55320fd9c025b652151b0a35e41704b9075a8dc853549379a692362be3166f4 |
| System | 4 |
| File | 04_economy/0x4460a1_ReceiveSaleOfferAnswer.md |
| Status | written |
| Build order | 0 |
| Tracker | 1533;129 |
| Rules | R7 |
| Arguments | stdcall ret 4; command:ptr@[ebp+8] (command 39 record) |
| Returns | none (eax is left holding the seller number; the caller does not use it) |
| Reads | command + 0x12 (u16 answer), + 0x14 (u16 seller player number) |
| Writes | 0x57e9a0:u32 seller answer cells (0x57e9a0 + 4 x player) |
| Random | none |
| Calls | none |
| Called by | 0x44717a ReceivedCommandApply |
| Data | none |
| Tests |  |

## What it does

Stores the answer to a sale offer (spec R7): the answer 16-bit value of a command 39 record (record + 0x12: 1 declined, 2 accepted, 3 offer withdrawn, 4 sale completed) goes into the answer cell of the seller named by record + 0x14, the 32-bit cell at 0x57e9a0 + 4 x seller. Nothing is checked.

## How it is used

Its only caller is 0x44717a, the receiver of command 39. The two offer boxes and the offer's sender read the cell (spec R7).

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x4460a1-0x4460a2
ptr command = argument 1                                         ; 0x4460a4
u32 answer = zx16(u16[command + 0x12])     # 1 declined, 2 accepted, 3 withdrawn, 4 completed ; 0x4460a7
u32 seller = zx16(u16[command + 0x14])                           ; 0x4460ab
u32[0x57e9a0 + seller * 4] seller_answer = answer                ; 0x4460af
frame pop ebp; ret 4                                             ; 0x4460b6-0x4460b7
```
