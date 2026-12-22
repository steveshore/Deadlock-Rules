# 0x44632e SendSkirineenInformationPurchase
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44632e |
| Name | SendSkirineenInformationPurchase |
| Range | 0x44632e-0x446356 40 sha256:bb246e31071e414d35cef4233d76568b541a780442c6ccca68936419e3b57d1e |
| System | 10 |
| File | 10_missions_events/0x44632e_SendSkirineenInformationPurchase.md |
| Status | written |
| Build order | 23 |
| Tracker | 1544 |
| Rules |  |
| Arguments | stdcall ret 8; player:ptr@[ebp+8] (player record of the buyer); territory:i32@[ebp+0xc] (territory number to view) |
| Returns | none (eax is left as 0x45dbb8 left it) |
| Reads | player + 0 (i8 player number) |
| Writes | none (0x446945 sends; SkirineenInformationPurchaseApply 0x45dbb8 writes) |
| Random | none |
| Calls | 0x446945 SendCommand; 0x45dbb8 SkirineenInformationPurchaseApply |
| Called by | 0x45dcb2 SkirineenInformationPurchaseDialogOpen |
| Data | none |
| Tests |  |

## What it does

Sends command 44, a Skirineen information purchase, from the buyer (player + 0) with the territory number and two zeros (0x446945), then carries out the purchase on this machine with SkirineenInformationPurchaseApply 0x45dbb8.

## How it is used

Called by the Spy Report button routine 0x45dcb2; the other machines carry out the purchase through the receiver ReceiveSkirineenInformationPurchase 0x446309.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                     ; 0x44632e-0x446332
i32 territory_number = argument 2     # territory to view           ; 0x446333
ptr player = argument 1     # player record of the buyer            ; 0x446336
SendCommand 0x446945(sx8(i8[player + 0]), 0x2c, territory_number, 0, 0)     # sends command 44 from the buyer (+ 0 player number) with the territory number ; 0x446339-0x446344
SkirineenInformationPurchaseApply 0x45dbb8(player, territory_number)     # carry out the purchase on this machine too ; 0x446349-0x44634b
frame pop esi; pop ebx; pop ebp; ret 8     # eax is left as 0x45dbb8 left it ; 0x446350-0x446353
```
