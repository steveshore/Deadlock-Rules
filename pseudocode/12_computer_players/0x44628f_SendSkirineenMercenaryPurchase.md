# 0x44628f SendSkirineenMercenaryPurchase
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44628f |
| Name | SendSkirineenMercenaryPurchase |
| Range | 0x44628f-0x4462bc 45 sha256:ad3d62315df72ab8595c1a1bea5b24859b53a6d377c737158230e4e97210d31c |
| System | 12 |
| File | 12_computer_players/0x44628f_SendSkirineenMercenaryPurchase.md |
| Status | written |
| Build order | 23 |
| Tracker | 1540 |
| Rules | F33.16; F14.1 |
| Arguments | stdcall ret 0xc; player:ptr@[ebp+8] (the buyer's player record); offer:i32@[ebp+0xc] (mercenary offer number 0 to 10); territory_number:i32@[ebp+0x10] (landing territory number) |
| Returns | none (eax is left as SkirineenMercenaryPurchaseApply 0x427fc0 left it) |
| Reads | player+0:i8 player number |
| Writes | none (SkirineenMercenaryPurchaseApply 0x427fc0 writes) |
| Random | none |
| Calls | 0x446945 SendCommand; 0x427fc0 SkirineenMercenaryPurchaseApply |
| Called by | 0x417800 ComputerPlayerOpeningScriptRun; 0x427d5b SkirineenMercenaryDialogCommand |
| Data | none |
| Tests |  |

## What it does

Buys Skirineen mercenaries (command 42): it sends the command from the buyer with the offer number and the landing territory number through 0x446945 (which sends only in a network game), then carries out the purchase on this machine with SkirineenMercenaryPurchaseApply 0x427fc0.

## How it is used

Called by the mercenary dialog's command 0x427d5b and the computer players' opening script runner 0x417800; the other machines run 0x427fc0 through ReceiveSkirineenMercenaryPurchase 0x446265.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi     ; 0x44628f-0x446294
i32 territory_number = argument 3     # landing territory number ; 0x446295
i32 offer = argument 2     # mercenary offer number 0 to 10 ; 0x446298
ptr player = argument 1     # the buyer's player record ; 0x44629b
SendCommand 0x446945(sx8(i8[player + 0]), 0x2a, offer, territory_number, 0)     # sends command 42 with the buyer's player number (only in a network game) ; 0x44629e-0x4462a8
SkirineenMercenaryPurchaseApply 0x427fc0(player, offer, territory_number)     # carries out the purchase on this machine ; 0x4462ad-0x4462b0
frame pop edi; pop esi; pop ebx; pop ebp; ret 0xc              ; 0x4462b5-0x4462b9
```
