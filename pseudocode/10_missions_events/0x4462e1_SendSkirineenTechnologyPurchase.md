# 0x4462e1 SendSkirineenTechnologyPurchase
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4462e1 |
| Name | SendSkirineenTechnologyPurchase |
| Range | 0x4462e1-0x446309 40 sha256:0aacc64f1624fc98d6d0396803992383c26ad9500df8b80761e5e4871d2cd700 |
| System | 10 |
| File | 10_missions_events/0x4462e1_SendSkirineenTechnologyPurchase.md |
| Status | written |
| Build order | 23 |
| Tracker | 1542 |
| Rules | Formulas 14 |
| Arguments | stdcall ret 8; player:ptr@[ebp+8] (the buyer's player record); technology:i32@[ebp+0xc] (technology number) |
| Returns | none (eax is left as 0x4275ed left it) |
| Reads | player + 0 (i8 player number) |
| Writes | none (SkirineenTechnologyPurchaseApply 0x4275ed writes) |
| Random | none |
| Calls | 0x446945 SendCommand; 0x4275ed SkirineenTechnologyPurchaseApply |
| Called by | 0x427824 SkirineenTechnologyDialogCommand |
| Data | none |
| Tests |  |

## What it does

Sends command 43, a Skirineen technology purchase (spec Formulas 14, command table .177963), from the buyer with the technology number through 0x446945, then carries out the purchase on this machine with SkirineenTechnologyPurchaseApply 0x4275ed.

## How it is used

Called by the technology dialog's Buy command 0x427824; the other machines run 0x4275ed through ReceiveSkirineenTechnologyPurchase 0x4462bc.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                 ; 0x4462e1-0x4462e5
i32 technology = argument 2     # technology number             ; 0x4462e6
ptr player = argument 1     # the buyer's player record         ; 0x4462e9
SendCommand 0x446945(sx8(i8[player + 0]), 0x2b, technology, 0, 0)     # sends command 43 from the buyer (player number at + 0) with the technology number ; 0x4462ec-0x4462f7
SkirineenTechnologyPurchaseApply 0x4275ed(player, technology)     # the purchase on this machine ; 0x4462fc-0x4462fe
frame pop esi; pop ebx; pop ebp; ret 8     # eax is left as 0x4275ed left it ; 0x446303-0x446306
```
