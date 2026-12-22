# 0x423210 RefuelCoverageOfAllPlayersRefresh
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x423210 |
| Name | RefuelCoverageOfAllPlayersRefresh |
| Range | 0x423210-0x4232da 202 sha256:13c0cf183a1523b90c0aa5f750873f88160a29f2e9adfc68adcdd62dee27fd89 |
| System | 8 |
| File | 08_units_movement/0x423210_RefuelCoverageOfAllPlayersRefresh.md |
| Status | written |
| Build order | 5 |
| Tracker | 783 |
| Rules | Formulas 26; F23.4 |
| Arguments | cdecl; none |
| Returns | none |
| Reads | 0x47fb68:i16 territory count; 0x4f241e:ptr territory records, 0x6ce bytes each (the address is used as a number); 0x56545e:ptr unit records, 560 of 0x5c bytes, to 0x571d9e (the address is used as a number); 0x571d9e:ptr end of the unit records (the address is used as a number); territory + 0x20 (i8 owner, -1 none), + 0x154 + 32 x square (ptr building anchored on the square, squares 0 to 35); building + 0x5 (i8 family), + 0x14 (u16 labor left); unit + 0x6 (i8 unit type), + 0x8 (i8 owner), + 0x3c (ptr territory) |
| Writes | territory + 0x6d + player:i8 refuel mark, set to 12 (out of reach) for players 0 to 6 in territory records 1 through the territory count |
| Random | none |
| Calls | 0x423152 RefuelCoverageOfOnePointMark |
| Called by | 0x441fd2 TerritoriesRefreshAtEndOfTurn |
| Data | buildings.csv; units.csv |
| Tests |  |

## What it does

Works out the refuel coverage of every player (Formulas 26, F23.4): sets every player's refuel mark to 12 in territory records 1 through the territory count, then marks the reach (0x423152) for the territory's owner once per finished building of family 8 (Airport, Military Airbase) or 12 (Fuel Depot) in each owned territory, in territory and square order, and last for each Shockwave Carrier (unit type 14) at its territory for its owner, in unit record order.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi        ; 0x423210-0x423215
ptr records = 0x4f241e     # territory records, 0x6ce bytes each  ; 0x423216
ptr territory = records + 0x6ce     # record 1                    ; 0x42321b-0x423221
while territory <= sx16(i16[0x47fb68]) * 0x6ce + records (unsigned)     # records 1 through the territory count; product signed, lower 32 bits kept; tested before the first pass ; 0x423236-0x423247
    i32 player = 0                                                ; 0x423223
    while player < 7 (signed)     # tested at the end of each pass; the first pass always runs ; 0x42322b-0x42322e
        u8[territory + 0x6d + player] = 12     # refuel mark: out of every refuel point's reach ; 0x423225
        player = player + 1                                       ; 0x42322a
    end
    territory = territory + 0x6ce                                 ; 0x423230
end
territory = records + 0x6ce     # record 1 again                  ; 0x423249-0x42324f
while territory <= sx16(i16[0x47fb68]) * 0x6ce + records (unsigned)     # tested before the first pass ; 0x42329a-0x4232ab
    if sx8(i8[territory + 0x20]) != -1     # owned (+0x20 owner; inc gives 0 for -1) ; 0x423251-0x423256
        i32 square = 0                                            ; 0x423258
        while square < 36 (signed)     # tested at the end of each pass; the first pass always runs ; 0x42328f-0x423292
            ptr building = u32[territory + 0x154 + square * 32]     # the building whose anchor square this is, 0 for none ; 0x42325a-0x42325f
            if building != 0 and u16[building + 0x14] == 0     # finished: no labor left ; 0x423266-0x42326f
                if sx8(i8[building + 0x5]) == 12 or sx8(i8[building + 0x5]) == 8     # family 12 Fuel Depot, family 8 Airport and Military Airbase ; 0x423271-0x423281
                    call 0x423152(territory, sx8(i8[territory + 0x20]))     # RefuelCoverageOfOnePointMark for the territory's owner ; 0x423283-0x423289
                end
            end
            square = square + 1                                   ; 0x42328e
        end
    end
    territory = territory + 0x6ce                                 ; 0x423294
end
ptr unit = 0x56545e     # unit records, 560 of 0x5c bytes, to 0x571d9e ; 0x4232ad-0x4232b2
while unit < 0x571d9e (unsigned)     # tested before the first pass ; 0x4232cd-0x4232d3
    if sx8(i8[unit + 0x6]) == 14     # unit type Shockwave Carrier (a free record has type 0) ; 0x4232b4-0x4232bb
        call 0x423152(u32[unit + 0x3c], sx8(i8[unit + 0x8]))     # RefuelCoverageOfOnePointMark at the carrier's territory (+0x3c) for its owner (+0x8) ; 0x4232bd-0x4232c5
    end
    unit = unit + 0x5c                                            ; 0x4232ca
end
frame pop edi; pop esi; pop ebx; pop ebp; ret                     ; 0x4232d5-0x4232d9
```
