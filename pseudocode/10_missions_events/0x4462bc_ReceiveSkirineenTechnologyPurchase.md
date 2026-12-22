# 0x4462bc ReceiveSkirineenTechnologyPurchase
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4462bc |
| Name | ReceiveSkirineenTechnologyPurchase |
| Range | 0x4462bc-0x4462e1 37 sha256:ae89eddb4f386d6a8b1ff993d20d408adbba316c6a0604e3bb272059e6a1a90d |
| System | 10 |
| File | 10_missions_events/0x4462bc_ReceiveSkirineenTechnologyPurchase.md |
| Status | written |
| Build order | 7 |
| Tracker | 1541;133 |
| Rules | Formulas 14 |
| Arguments | stdcall ret 4; command:ptr@[ebp+8] (command 43 record) |
| Returns | none (eax is left as 0x4275ed left it) |
| Reads | command + 0x10 (u16 buyer's player number), + 0x12 (u16 technology number); 0x4ed50c:player records of 0x25e bytes (the address is used as a number to form the record address) |
| Writes | none (SkirineenTechnologyPurchaseApply 0x4275ed writes) |
| Random | none |
| Calls | 0x4275ed SkirineenTechnologyPurchaseApply |
| Called by | 0x44717a ReceivedCommandApply |
| Data | none |
| Tests |  |

## What it does

Receives command 43, a Skirineen technology purchase (spec Formulas 14, command table .177963): turns the buyer's player number into the player record and runs SkirineenTechnologyPurchaseApply 0x4275ed with the technology number.

## How it is used

Its only caller is the command receiver 0x44717a (command 43). The command is sent by 0x4462e1, which also runs 0x4275ed itself on the buyer's machine.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x4462bc-0x4462bd
ptr command = argument 1     # command 43 record                ; 0x4462bf
ptr player = 0x4ed50c + zx16(u16[command + 0x10]) * 0x25e     # + 0x10 buyer's player number; player records of 0x25e bytes ; 0x4462c2-0x4462cc
i32 technology = zx16(u16[command + 0x12])     # + 0x12 technology number ; 0x4462d2
SkirineenTechnologyPurchaseApply 0x4275ed(player, technology)              ; 0x4462d6-0x4462d8
frame pop ebp; ret 4                                             ; 0x4462dd-0x4462de
```
