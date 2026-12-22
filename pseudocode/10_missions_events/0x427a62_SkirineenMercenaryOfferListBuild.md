# 0x427a62 SkirineenMercenaryOfferListBuild
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x427a62 |
| Name | SkirineenMercenaryOfferListBuild |
| Range | 0x427a62-0x427ad1 111 sha256:77cadd753559f8ec48d59358a6e2e8351fde1d885498a775a720df7d2ced8f20 |
| System | 10 |
| File | 10_missions_events/0x427a62_SkirineenMercenaryOfferListBuild.md |
| Status | written |
| Build order | 6 |
| Tracker | 889 |
| Rules | F14.1 |
| Arguments | stdcall ret 4; player:ptr@[ebp+8] (player record) |
| Returns | none (eax is left as the last step left it) |
| Reads | player + 0x3e (u32 mercenaries bought, bit n for offer n); 0x478268:i32 mercenary table + 0 first turn offered (36-byte records, offer n at 0x478268 + 36 x n); 0x4ed500:i32 turn number (compared signed); 0x4bf910:i32 open mercenary offer count |
| Writes | 0x4bf910:i32 open mercenary offer count (set to 0, then up by 1 per offer listed); 0x4bf890:u32 open mercenary offer list (8-byte entries, room for 16): + 0 offer number; 0x4bf894:i32 open mercenary offer list + 4 price |
| Random | none |
| Calls | 0x427a34 SkirineenMercenaryPrice |
| Called by | 0x427c82 SkirineenMercenaryDialogInitialize |
| Data | strings.json#tables.name_tables.mercenary_offer_names |
| Tests |  |

## What it does

Builds the list of mercenaries the colony can buy (spec F14.1): offers 10 down to 0 (newest first), each not yet bought (player + 0x3e bit) whose first turn is at most the turn number (signed), as an entry of the offer number and its price (SkirineenMercenaryPrice 0x427a34); it stops at 16 entries, which 11 offers never reach.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi ; 0x427a62-0x427a67
ptr player = argument 1     # player record                     ; 0x427a68
u32[0x4bf910] = 0     # open mercenary offer count               ; 0x427a6b-0x427a6d
i32 offer = 10     # newest offer first                          ; 0x427a72
i32 bought_bit = 0x400     # bit of the offer in player + 0x3e   ; 0x427a77
while offer >= 0 (signed)     # tested at the end of each pass; the first pass always runs ; 0x427ac6-0x427ac8
    if (u32[player + 0x3e] & bought_bit) == 0     # not yet bought by this colony ; 0x427a7c-0x427a7f
        if i32[0x478268 + offer * 36] <= i32[0x4ed500] (signed)     # first turn offered (mercenary table + 0) against the turn number ; 0x427a81-0x427a91
            u32[0x4bf890 + u32[0x4bf910] * 8] = offer     # open mercenary offer list, 8-byte entries: + 0 offer ; 0x427a93-0x427a98
            u32[0x4bf894 + u32[0x4bf910] * 8] = SkirineenMercenaryPrice 0x427a34(player, offer)     # + 4 price ; 0x427a9f-0x427aac
            u32[0x4bf910] = u32[0x4bf910] + 1                    ; 0x427ab3
            if i32[0x4bf910] >= 16 (signed), return     # the list holds at most 16; jumps to the frame exit ; 0x427ab9-0x427ac1
        end
    end
    offer = offer - 1                                            ; 0x427ac3
    bought_bit = bought_bit >> 1     # signed shift; the value stays positive ; 0x427ac4
end
frame pop edi; pop esi; pop ebx; pop ebp; ret 4            ; 0x427aca-0x427ace
```
