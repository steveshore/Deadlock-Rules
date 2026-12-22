# 0x4461a4 SendSaleOffer
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4461a4 |
| Name | SendSaleOffer |
| Range | 0x4461a4-0x446203 95 sha256:171b83b5e959b02ffd2d07b55b64b39812f4acee4e792f759727847bf5252e28 |
| System | 4 |
| File | 04_economy/0x4461a4_SendSaleOffer.md |
| Status | written |
| Build order | 23 |
| Tracker | 1536 |
| Rules | R7; Diplomacy |
| Arguments | stdcall ret 0x14; source:ptr@[ebp+8] (the seller's territory record); destination:ptr@[ebp+0xc] (the target territory record); resource:i32@[ebp+0x10] (1 to 10); amount:i32@[ebp+0x14]; price:i32@[ebp+0x18] (credits per unit; only its low 8 bits are sent) |
| Returns | i32@eax the end code of the seller's waiting box (0x434904 treats 1 as declined and 4 as accepted) |
| Reads | 0x4dd920:u32 local player; 0x4dd8bc:u32 program handle; 0x4dd8c4:u32 main window; source + 0x1a (i16 territory number); destination + 0x1a (i16 territory number), + 0x20 (i8 owner) |
| Writes | none |
| Random | none |
| Calls | 0x446945 SendCommand; 0x465ab5 |
| Called by | 0x434904 StockpileDropOnWorldMapTerritory |
| Data | none |
| Tests |  |

## What it does

Offers resources for sale to another colony (spec R7): sends command 38 from the local player with the territory pair (source number << 8 | destination number), the amount and resource << 8 | (price & 0xff), then opens the seller's waiting box (dialog 10400, procedure 0x4551f4, parameter the buyer's player number) and returns its end code.

## How it is used

Called by the resource drop 0x434904 (0x434a9f) for a territory of another colony, except when this machine is the host and the buyer is a computer player (then the drop counts the offer as declined without sending it).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                           ; 0x4461a4-0x4461a7
ptr destination = argument 2     # the target territory record ; 0x4461a8
i32 resource_and_price = (argument 3 << 8) | (argument 5 & 0xff)     # resource << 8 | price per unit, wraps ; 0x4461ab-0x4461ba
i32 pair = (sx16(i16[argument 1 + 0x1a]) << 8) | sx16(i16[destination + 0x1a])     # source number << 8 | destination number ; 0x4461c0-0x4461ce
SendCommand 0x446945(u32[0x4dd920], 0x26, pair, argument 4, resource_and_price)     # sends command 38 (the offer) from the local player; argument 4 is the amount ; 0x4461bc-0x4461bd, 0x4461d0-0x4461d9
i32 result = DialogBoxParamA 0x465ab5(u32[0x4dd8bc], 0x28a0, u32[0x4dd8c4], 0x4551f4, sx8(i8[destination + 0x20]))     # the seller's waiting box, dialog 10400, parameter the buyer's number ; 0x4461de-0x4461f9
return result                                                    ; 0x446200
frame pop ebx; pop ebp; ret 0x14     # returns result in eax ; 0x4461fe-0x446200
```
