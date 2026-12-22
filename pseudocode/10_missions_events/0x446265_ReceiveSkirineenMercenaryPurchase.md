# 0x446265 ReceiveSkirineenMercenaryPurchase
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x446265 |
| Name | ReceiveSkirineenMercenaryPurchase |
| Range | 0x446265-0x44628f 42 sha256:965913ba2031e4dedab02c204ac453a2e5013be6aaf53a5ac7e49d656e7354d6 |
| System | 10 |
| File | 10_missions_events/0x446265_ReceiveSkirineenMercenaryPurchase.md |
| Status | written |
| Build order | 22 |
| Tracker | 1539;132 |
| Rules | Formulas 14 |
| Arguments | stdcall ret 4; command:ptr@[ebp+8] (command 42 record) |
| Returns | none (eax is left as 0x427fc0 left it) |
| Reads | command + 0x10 (u16 buyer's player number), + 0x12 (u16 mercenary offer number), + 0x14 (u16 landing territory number); 0x4ed50c:player records of 0x25e bytes (the address is used as a number to form the record address) |
| Writes | none (SkirineenMercenaryPurchaseApply 0x427fc0 writes) |
| Random | none |
| Calls | 0x427fc0 SkirineenMercenaryPurchaseApply |
| Called by | 0x44717a ReceivedCommandApply |
| Data | none |
| Tests |  |

## What it does

Receives command 42, a Skirineen mercenary purchase (spec Formulas 14, command table .177900): turns the buyer's player number into the player record and runs SkirineenMercenaryPurchaseApply 0x427fc0 with the offer number and the landing territory number.

## How it is used

Its only caller is the command receiver 0x44717a (command 42). The command is sent by 0x44628f, which also runs 0x427fc0 itself on the buyer's machine.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x446265-0x446266
ptr command = argument 1     # command 42 record                ; 0x446268
ptr player = 0x4ed50c + zx16(u16[command + 0x10]) * 0x25e     # + 0x10 buyer's player number; player records of 0x25e bytes ; 0x44626b-0x446275
i32 offer = zx16(u16[command + 0x12])     # + 0x12 mercenary offer number 0 to 10 ; 0x44627b
i32 territory_number = zx16(u16[command + 0x14])     # + 0x14 landing territory number ; 0x44627f
SkirineenMercenaryPurchaseApply 0x427fc0(player, offer, territory_number) ; 0x446283-0x446286
frame pop ebp; ret 4     # eax is left as 0x427fc0 left it      ; 0x44628b-0x44628c
```
