# 0x457d00 CombatReportPickerWatchableBattleTerritoriesMark
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x457d00 |
| Name | CombatReportPickerWatchableBattleTerritoriesMark |
| Range | 0x457d00-0x457e30 304 sha256:d992c4152a3981fa81b0675b580e2b1b27bc470555379de1dd7522b8591666b8 |
| System | 13 |
| File | 13_interface/0x457d00_CombatReportPickerWatchableBattleTerritoriesMark.md |
| Status | written |
| Build order | 1 |
| Tracker | 1929 |
| Rules | F37.6 |
| Arguments | cdecl, no arguments |
| Returns | none |
| Reads | 0x47fa78:ptr local player record (+0 i8 player number); 0x47fb68:i16 territory count; 0x4d1d14:u32 developer see-all switch; 0x4f241e:territory records, 0x6ce bytes each, territory n at 0x4f241e + 0x6ce x n (the address is used as a number; records 0 to the territory count, count + 1 records): territory+0x5c0 (u16 neighbor bit values, value w bit b = territory 16w + b; 16-bit values 0 up to, but not including, (count + 15) / 16), territory+0x1c (u32 flags) |
| Writes | 0x4f241e:territory records: territory+0x1c (u32 flags: 0x4 set on records 0 to the territory count, then cleared on each neighbor territory with a battle that can be watched) |
| Random | none |
| Calls | 0x42f6c7 BattleRecordOfTerritoryWatchableByPlayer |
| Called by | 0x457e6b CombatReportPickerInitialize |
| Data | none |
| Tests |  |

## What it does

Marks the territories of the Combat Reports picker: sets flag 0x4 (not selectable) on territory records 0 to the territory count, then, for each neighbor bit of each of those territories, clears the flag on the neighbor when BattleRecordOfTerritoryWatchableByPlayer 0x42f6c7 finds a battle there the local player can watch, or, with the developer see-all switch on, one that player 1, 2, 3, 4, 5 or 6 can watch.

## How it is used

Called by the Combat Reports picker's initialization 0x457e6b after FlagBitsOfAllTerritoriesClear 0x4350f5(6) and before CombatReportPickerFirstBattleTerritorySelect 0x457e30, which takes the first territory left without flag 0x4 (none: the dialog ends with -1).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0xc; push ebx; push esi; push edi ; 0x457d00-0x457d08
# pass 1: set flag 0x4 (not selectable in the territory picker) on territory records 0 to the territory count, count + 1 records
i32 territory_index = 0                                        ; 0x457d09-0x457d0b
ptr territory = 0x4f241e     # territory records, 0x6ce bytes each ; 0x457d0e
while sx16(i16[0x47fb68]) >= territory_index (signed)     # territory count; tested before each pass ; 0x457d15, 0x457d28-0x457d32
    u32[territory + 0x1c] = u32[territory + 0x1c] | 4          ; 0x457d17-0x457d1a
    territory_index = territory_index + 1                      ; 0x457d1e
    territory = territory + 0x6ce                              ; 0x457d21
end
# pass 2: for each neighbor of each territory, clear flag 0x4 when a battle there can be watched
territory_index = 0                                            ; 0x457d34-0x457d36
territory = 0x4f241e                                           ; 0x457d39
while sx16(i16[0x47fb68]) >= territory_index (signed)     # tested before each pass ; 0x457d40, 0x457e19-0x457e23
    i32 word_index = 0                                         ; 0x457d45-0x457d47
    while (sx16(i16[0x47fb68]) + 15) / 16 > word_index (signed)     # division rounds toward zero (add 15 more when negative, then sar 4); tested before each pass ; 0x457d4a, 0x457df2-0x457e09
        u16 neighbor_bits = u16[territory + 0x5c0 + word_index * 2]     # neighbor bit 16-bit value ; 0x457d4f-0x457d55
        i32 bit_index = 0                                      ; 0x457d5d
        while bit_index < 16 (signed)     # tested at the end of each pass; the first pass always runs ; 0x457de6-0x457de9
            if (neighbor_bits & 1) != 0                       ; 0x457d5f-0x457d64
                i32 neighbor = (word_index << 4) + bit_index     # territory number ; 0x457d66-0x457d6c
                i32 battle = BattleRecordOfTerritoryWatchableByPlayer 0x42f6c7(neighbor, sx8(i8[u32[0x47fa78] + 0]))     # local player record + 0, player number ; 0x457d6e-0x457d78
                if battle == 0 and u32[0x4d1d14] != 0     # developer see-all switch ; 0x457d7d-0x457d88
                    battle = BattleRecordOfTerritoryWatchableByPlayer 0x42f6c7(neighbor, 1) ; 0x457d8a-0x457d8d
                    if battle == 0, battle = BattleRecordOfTerritoryWatchableByPlayer 0x42f6c7(neighbor, 2) ; 0x457d92-0x457d99
                    if battle == 0, battle = BattleRecordOfTerritoryWatchableByPlayer 0x42f6c7(neighbor, 3) ; 0x457d9e-0x457da5
                    if battle == 0, battle = BattleRecordOfTerritoryWatchableByPlayer 0x42f6c7(neighbor, 4) ; 0x457daa-0x457db1
                    if battle == 0, battle = BattleRecordOfTerritoryWatchableByPlayer 0x42f6c7(neighbor, 5) ; 0x457db6-0x457dbd
                    if battle == 0, battle = BattleRecordOfTerritoryWatchableByPlayer 0x42f6c7(neighbor, 6)     # players 1 to 6 only, not player 0 ; 0x457dc2-0x457dc9
                end
                if battle != 0                                 ; 0x457dce-0x457dd0
                    ptr neighbor_record = neighbor * 0x6ce + 0x4f241e     # signed multiply, lower 32 bits kept ; 0x457dd2-0x457dd8
                    u32[neighbor_record + 0x1c] = u32[neighbor_record + 0x1c] & 0xfffffffb     # clear flag 0x4: selectable ; 0x457dde
                end
            end
            bit_index = bit_index + 1                          ; 0x457de2
            neighbor_bits = trunc16(sx16(neighbor_bits) >> 1)     # sar, rounds toward minus infinity; the copied sign bit is never tested, as the loop stops after 16 bits ; 0x457de3
        end
        word_index = word_index + 1                            ; 0x457def
    end
    territory_index = territory_index + 1                      ; 0x457e0f
    territory = territory + 0x6ce                              ; 0x457e12
end
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret     # returns nothing ; 0x457e29-0x457e2f
```
