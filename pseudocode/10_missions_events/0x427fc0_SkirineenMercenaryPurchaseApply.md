# 0x427fc0 SkirineenMercenaryPurchaseApply
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x427fc0 |
| Name | SkirineenMercenaryPurchaseApply |
| Range | 0x427fc0-0x4280c8 264 sha256:f3d99e1124a59cb1952c4fdf7726508a5cac0bd0890876a892dc8ad487ec52d8 |
| System | 10 |
| File | 10_missions_events/0x427fc0_SkirineenMercenaryPurchaseApply.md |
| Status | written |
| Build order | 22 |
| Tracker | 897 |
| Rules | F14.1 |
| Arguments | stdcall ret 0xc; player:ptr@[ebp+8] (the buyer's player record); offer:i32@[ebp+0xc] (mercenary offer number 0 to 10); territory_number:i32@[ebp+0x10] (landing territory number) |
| Returns | none (eax is left as the last step left it) |
| Reads | 0x47826c:u32 mercenary table + 4 unit type (36-byte records from 0x478268, offer n at 0x478268 + 36 x n); 0x478270:u16 mercenary table + 8 value (0 in every record); 0x4a13b8:ptr mercenary name strings (one pointer per offer, 11); 0x498551:i8 unit table byte 17 move type (24-byte records from 0x498540; 1 land); 0x4f241e:territory records (0x6ce bytes each, territory n at 0x4f241e + n x 0x6ce; the address is used as a number); 0x4f243f:u8 territory records + 0x21 terrain (0 ocean); 0x47fa9c:u32 view (0 world view, 1 settlement view); 0x4783f4:text DEBUG.TXT line 'Not Enough money in _SkirBlackUnit'; player + 0 (i8 player number), + 0xc (i32 treasury), + 0x3e (u32 mercenaries bought); unit + 0x6 (i8 unit type) |
| Writes | player + 0xc (i32 treasury, less the price); player + 0x3e (u32 mercenaries bought, bit of the offer set); unit + 0x28 (u16 experience, from the mercenary table + 8); unit + 0xb (text, the mercenary's name with its ending zero byte); unit + 0x2 (u16 covert hit mark, bit 0 set); the new unit through UnitCreateInTerritory 0x422656; the deal log through SkirineenDealLogAdd 0x448491 |
| Random | none |
| Calls | 0x427a34 SkirineenMercenaryPrice; 0x422656 UnitCreateInTerritory; 0x42243d UnitBoardSeaTransport; 0x448491 SkirineenDealLogAdd; 0x425168 MapAreaRedraw; 0x430287 DebugLogMessageWrite |
| Called by | 0x446265 ReceiveSkirineenMercenaryPurchase; 0x44628f SendSkirineenMercenaryPurchase |
| Data | strings.json#tables.name_tables.mercenary_offer_names; strings.json#tables.string_pointers; units.csv |
| Tests |  |

## What it does

Carries out a Skirineen mercenary purchase, command 42 (spec F14.1, Formulas 14): works out the price (0x427a34), creates a unit of the offer's type for the buyer in the landing territory (0x422656), and only then checks the treasury: below the price (signed) it writes a DEBUG.TXT line and the new unit stays unpaid. Otherwise it charges the price, sets the unit's experience 16-bit value from the mercenary table (0), names it from the mercenary name list, sets the colony's bought bit for the offer and the unit's flag bit 0, puts a land unit landing in an ocean territory aboard a Sea Transport (0x42243d), logs the deal as kind 3 in the landing territory, and redraws the map part in the world view.

## How it is used

Run on the buyer's machine by the sender 0x44628f (from the mercenary dialog's Buy 0x427d5b, or the opening script runner 0x417800 with the home territory) after it sends command 42, and on the other machines by ReceiveSkirineenMercenaryPurchase 0x446265. Both senders test the treasury against 0x427a34 first (0x427e34, 0x417bd4), so the unpaid-unit branch is reached only on a machine whose copy of the buyer's treasury differs. The routine draws no random number itself; UnitBoardSeaTransport 0x42243d draws nothing (a unit it disbands is sent with 0x44575c, and SendCommand 0x446945 applies received commands only while it waits for a computer player in a network game); the only draws are those of MapAreaRedraw 0x425168, last (0x4280ae) and only in the world view (0x4280a5): in the isometric view the music tick 0x44f5a3 can draw from the first generator, at most once per tick and only when a track ends during the drawing; the top-down view draws nothing.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8 (locals: price at [ebp - 4], move type at [ebp - 8]); push ebx; push esi; push edi ; 0x427fc0-0x427fc8
i32 offer = argument 2     # mercenary offer number 0 to 10    ; 0x427fc9
ptr player = argument 1     # the buyer's player record         ; 0x427fcc
i32 price = SkirineenMercenaryPrice 0x427a34(player, offer)     # worked out afresh on this machine ; 0x427fcf-0x427fd6
# the unit is made before the treasury is checked
ptr unit = UnitCreateInTerritory 0x422656(0x4f241e + argument 3 * 0x6ce, sx8(i8[player + 0]), u32[0x47826c + offer * 36])     # territory record of the landing territory (argument 3); player number; mercenary table + 4 unit type ; 0x427fd9-0x427ffa
if unit == 0, go to done     # no room for the unit or no free unit record: nothing else happens ; 0x427ffc-0x427ffe
if i32[player + 0xc] < price (signed)     # treasury below the price ; 0x428004-0x42800a
    DebugLogMessageWrite 0x430287(0x4783f4)     # DEBUG.TXT line 'Not Enough money in _SkirBlackUnit'; the unit made above stays ; 0x4280b5-0x4280ba
else
    i32 move_type = sx8(i8[0x498551 + sx8(i8[unit + 0x6]) * 24])     # unit table byte 17 move type of the unit's type (+ 0x6) ; 0x428010-0x42801f
    i32[player + 0xc] = i32[player + 0xc] - price     # treasury    ; 0x428022-0x428025
    u16[unit + 0x28] = u16[0x478270 + offer * 36]     # mercenary table + 8 16-bit value (0 in every record) into the unit's experience ; 0x428028-0x428033
    copy the text at u32[0x4a13b8 + offer * 4], with its ending zero byte, to unit + 0xb     # the mercenary's name from the name list (strlen, then 4-byte and 1-byte copies; no length limit) ; 0x428037-0x428065
    u32[player + 0x3e] = u32[player + 0x3e] | (1 << (offer & 31))     # mercenaries bought: bit of the offer ; 0x428066-0x42806f
    u16[unit + 0x2] = u16[unit + 0x2] | 1     # unit + 0x2 flags, bit 0: the unit counts of 0x430f04 show such a unit of another colony only with the debug see-all switch 0x4d1d14 on (0x430f41-0x430f4e) ; 0x428072
    if move_type == 1 and u8[0x4f243f + argument 3 * 0x6ce] == 0     # a land unit in an ocean territory (territory + 0x21 terrain 0) ; 0x428077-0x42808c
        UnitBoardSeaTransport 0x42243d(unit)     # its result is not read ; 0x42808e-0x42808f
    end
    SkirineenDealLogAdd 0x448491(sx8(i8[player + 0]), argument 3, 3, price)     # logged in the landing territory, kind 3 units ; 0x428094-0x4280a0
    if u32[0x47fa9c] == 0     # view: 0 world view                 ; 0x4280a5-0x4280ac
        MapAreaRedraw 0x425168()     # redraw the map part ; 0x4280ae
    end
    go to done     # jumps over the DEBUG.TXT call to the frame exit ; 0x4280b3
end
done: frame pop edi; pop esi; pop ebx; pop ecx; pop ecx; pop ebp; ret 0xc     # returns nothing; eax is left as the last step left it ; 0x4280bf-0x4280c5
```
