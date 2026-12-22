# 0x443f34 ShippingPriceBetweenTerritories
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x443f34 |
| Name | ShippingPriceBetweenTerritories |
| Range | 0x443f34-0x443f61 45 sha256:d8b7abf8a765636f800c09308aec2d9cdf97add0d52a5d3dc94d65174cd9c71e |
| System | 4 |
| File | 04_economy/0x443f34_ShippingPriceBetweenTerritories.md |
| Status | written |
| Build order | 2 |
| Tracker | 1455 |
| Rules | F22.2 |
| Arguments | stdcall ret 8; source:ptr@[ebp+8] (territory record); destination:ptr@[ebp+0xc] (territory record) |
| Returns | i32@eax the shipping price per unit for the source's owner, 0 when the source has no owner |
| Reads | source + 0x20 (i8 owner, -1 none) |
| Writes | none |
| Random | none |
| Calls | 0x443e2a ShippingRouteTier; 0x443e91 ShippingPricePerUnit |
| Called by | 0x443bb7 MoveResourcesByHandApply; 0x443c1e ResourceSaleBetweenColonies; 0x44fd5f TransferMaterialsDialogInitialize; 0x45541a SaleOfferBuyerDialogProcedure |
| Data | none |
| Tests |  |

## What it does

Gives the shipping price per unit from source to destination (spec F22.2, F22.1): 0 when the source has no owner, else the route tier (0x443e2a) priced for the source's owner (0x443e91).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                           ; 0x443f34-0x443f37
ptr source = argument 1                                          ; 0x443f38
i32 price = 0                                                    ; 0x443f3b
i32 owner = sx8(i8[source + 0x20])     # source territory owner  ; 0x443f3d
if sx8(i8[source + 0x20]) + 1 != 0     # the source has an owner (not -1) ; 0x443f41-0x443f46
    i32 tier = ShippingRouteTier 0x443e2a(source, argument 2)     # destination territory ; 0x443f48-0x443f4c
    price = ShippingPricePerUnit 0x443e91(tier, owner)           ; 0x443f51-0x443f58
end
return price                                                     ; 0x443f5a
frame pop ebx; pop ebp; ret 8                                    ; 0x443f5c-0x443f5e
```
