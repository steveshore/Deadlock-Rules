# 0x41844c CommerceMinisterBarSharesSet
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41844c |
| Name | CommerceMinisterBarSharesSet |
| Range | 0x41844c-0x4186cc 640 sha256:cf086e51e9cd68426b19421dc1889664f734f56f76ed764e55da9eb801797ebb |
| System | 12 |
| File | 12_computer_players/0x41844c_CommerceMinisterBarSharesSet.md |
| Status | written |
| Build order | 24 |
| Tracker | 581 |
| Rules | F33.12 |
| Arguments | cdecl; none (it works on the colony territory list 0x4b4d60 that the caller 0x41875c has filled) |
| Returns | none (eax is left as the last call or instruction left it) |
| Reads | 0x4b4d60:the colony's territory list ring, first entry (+ 0 territory pointer, + 4 next entry; the address is used as a number, the start and end of the walk); entry + 0 (ptr territory), + 4 (ptr next entry); territory + 0x154 + 32 x square (ptr building on each of the 36 squares, 0 for none); building + 0xe (i8 owning minister number, 3 Commerce), + 0x5 (i8 family 1 to 14), + 0x19 + bar (i8 share % of the upgrade bar), + 0x1e + bar (i8 bar code of bars 0 to 3, 0 for none); 0x476958:i32 resource each bar code counts as (18 entries, -1 none); 0x4b5758:i16 demand by resource (12 values, to 0x4b5770); 0x4b57d4:i32 Commerce stock sums by resource (12 entries, to 0x4b5804); 0x4b5756:i16 read as demand entry -1 for a bar code with no resource (upper half of 0x4b5754, the Defense minister's wanted building type); 0x4b57d0:i32 read as stock entry -1 for a bar code with no resource (entry 11 of the resources in priority order 0x4b57a4) |
| Writes | none (only its own stack: four bar shares and per-family arrays; the shares reach the buildings through SendBuildingBarShares 0x445cb7) |
| Random | none |
| Calls | 0x45f34c; 0x412e57 ComputerPlayerBuildingBarIndexOfKind; 0x445cb7 SendBuildingBarShares |
| Called by | 0x41875c CommerceMinisterOrders |
| Data | formula_tables.json#tables.bar_resource |
| Tests |  |

## What it does

For every building the Commerce minister (minister number 3) owns in the colony's territories, works out four bar shares and sends them (command 25): construction 100 when it has a construction bar; else, for a building with an upgrade bar whose upgrade share is already 100, upgrade 100; else every bar whose resource demand (0x4b5758) is above the Commerce stock sum (0x4b57d4), and every energy bar, is turned on at 100 (an endurium bar turned on sets the iron bar to 0 and is not counted), then the shares above 0 are divided by the count turned on (signed, rounds toward zero), or with none counted every bar in use gets 100 divided by the bars in use. Then for each family 1 to 14 it sends upgrade 100 (other bars 0) to the family's pick across the colony: the last building found already upgrading, else the first with an upgrade bar.

## How it is used

Called once by the Commerce minister's orders 0x41875c, after it places its buildings and before it staffs them (0x4170ea); the first pick of a family is sent twice in the same call, its production shares first and upgrade 100 last.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x114; push ebx; push esi; push edi ; 0x41844c-0x418457
# locals: ptr upgrade_building_by_family[15] at [ebp - 0x50]; ptr upgrade_territory_by_family[15] at [ebp - 0x8c];
# i32 no_construction_count_by_family[15] at [ebp - 0xc8]; i32 upgrade_bar_count_by_family[15] at [ebp - 0x104]; u32 bar_shares[4] at [ebp - 0x114]
ptr entry = 0x4b4d60     # first entry of the colony's territory list ring (+ 0 territory, + 4 next entry) ; 0x418458
call 0x45f34c(address of upgrade_building_by_family, 0, 60)     # C runtime memset: 15 entries cleared; cdecl ; 0x41845f-0x41846c
call 0x45f34c(address of upgrade_bar_count_by_family, 0, 60)     # C runtime memset: 15 entries cleared; cdecl ; 0x41846f-0x41847f
call 0x45f34c(address of no_construction_count_by_family, 0, 60)     # C runtime memset: 15 entries cleared; cdecl ; 0x418482-0x418492
# upgrade_territory_by_family is not cleared: an entry is read only where upgrade_building_by_family's entry was set with it
while entry != 0x4b4d60     # tested at the end of each pass; the first pass always runs ; 0x418665-0x41866d
    ptr territory = u32[entry + 0]                           ; 0x418495-0x41849a
    i32 square = 0                                           ; 0x41849d-0x41849f
    while square < 36 (signed)     # tested at the end of each pass; the first pass always runs ; 0x418652-0x418656
        ptr building = u32[territory + 0x154 + square * 32]     # building on the square, 0 for none (shift by 5 wraps) ; 0x4184a2-0x4184ab
        if building != 0 and sx8(i8[building + 0xe]) == 3     # owned by the Commerce minister (minister number 3) ; 0x4184b2-0x4184c1
            i32 construction_bar = ComputerPlayerBuildingBarIndexOfKind 0x412e57(building, 2)     # bar code 2 construction; index 0 to 4, -1 for none ; 0x4184c7-0x4184cf
            i32 upgrade_bar = ComputerPlayerBuildingBarIndexOfKind 0x412e57(building, 17)     # bar code 17 upgrade; index 0 to 4, -1 for none ; 0x4184d1-0x4184d9
            i32 shares_set = 0                               ; 0x4184db-0x4184dd
            call 0x45f34c(address of bar_shares, 0, 16)     # C runtime memset: bar_shares cleared; cdecl ; 0x4184e0-0x4184f0
            if construction_bar == -1                        ; 0x4184f3-0x4184f6
                i32[ebp - 0xc8 + sx8(i8[building + 5]) * 4] = i32[ebp - 0xc8 + sx8(i8[building + 5]) * 4] + 1     # no_construction_count_by_family[family]; never read ; 0x4184f8-0x4184fc
            end
            if construction_bar != -1                        ; 0x418503-0x418506
                u32[ebp - 0x114 + construction_bar * 4] = 100     # bar_shares[construction_bar]; index 4 would land on upgrade_bar_count_by_family[0] ; 0x418508
                shares_set = 1                               ; 0x418513-0x41851a
            else
                if upgrade_bar != -1                         ; 0x41851c-0x41851f
                    if sx8(i8[building + 0x19 + upgrade_bar]) == 100     # building + 0x19 + bar: share %; already upgrading ; 0x418521-0x418529
                        u32[ebp - 0x114 + upgrade_bar * 4] = 100     # bar_shares[upgrade_bar]; the other bars stay 0 ; 0x41852b
                        u32[ebp - 0x50 + sx8(i8[building + 5]) * 4] = building     # upgrade_building_by_family[family] (building + 5 family) ; 0x418536-0x41853a
                        u32[ebp - 0x8c + sx8(i8[building + 5]) * 4] = territory     # upgrade_territory_by_family[family] ; 0x41853e-0x418545
                        shares_set = 1                       ; 0x41854c-0x418553
                    else
                        if i32[ebp - 0x104 + sx8(i8[building + 5]) * 4] == 0     # upgrade_bar_count_by_family[family]: the first of its family with an upgrade bar ; 0x418555-0x418561
                            u32[ebp - 0x50 + sx8(i8[building + 5]) * 4] = building     # upgrade_building_by_family[family] ; 0x418563-0x418567
                            u32[ebp - 0x8c + sx8(i8[building + 5]) * 4] = territory     # upgrade_territory_by_family[family] ; 0x41856b-0x418572
                        end
                        u32[ebp - 0x114 + upgrade_bar * 4] = 0     # bar_shares[upgrade_bar]; it then goes through the production bars below ; 0x418579-0x41857b
                    end
                    i32[ebp - 0x104 + sx8(i8[building + 5]) * 4] = i32[ebp - 0x104 + sx8(i8[building + 5]) * 4] + 1     # upgrade_bar_count_by_family[family] ; 0x418582-0x418586
                end
            end
            if shares_set == 0     # production: bars turned on by demand ; 0x41858d-0x418591
                i32 bars_on = 0                              ; 0x418597
                i32 bars_in_use = 0                          ; 0x418599-0x41859b
                i32 bar = 0                                  ; 0x41859e
                while bar < 4 (signed)     # tested at the end of each pass; the first pass always runs ; 0x4185fa-0x4185fd
                    i32 code = sx8(i8[building + 0x1e + bar])     # building + 0x1e + bar: bar code, 0 for no bar ; 0x4185a0
                    if code != 0                             ; 0x4185a5-0x4185a7
                        bars_in_use = bars_in_use + 1        ; 0x4185a9
                        i32 resource = i32[0x476958 + code * 4]     # resource each bar code counts as, -1 for none (then index -1 reads the 16-bit value at 0x4b5756 and the 32-bit number at 0x4b57d0) ; 0x4185ac, 0x4185bb
                        if sx16(i16[0x4b5758 + resource * 2]) > i32[0x4b57d4 + resource * 4] (signed) or i32[0x476958 + code * 4] == 2     # demand above the Commerce stock sum, or an energy bar ; 0x4185b3, 0x4185c2-0x4185d3
                            if code == 4     # endurium bar: turns the iron bar off and is not counted ; 0x4185d5-0x4185d8
                                u32[ebp - 0x114 + ComputerPlayerBuildingBarIndexOfKind 0x412e57(building, 3) * 4] = 0     # bar_shares[iron bar] (bar code 3); index -1 would land on the saved ebx at [ebp - 0x118] ; 0x4185da-0x4185eb
                            else
                                bars_on = bars_on + 1        ; 0x4185ed
                            end
                            u32[ebp - 0x114 + bar * 4] = 100     # bar_shares[bar] ; 0x4185ee
                        end
                    end
                    bar = bar + 1                            ; 0x4185f9
                end
                bar = 0                                      ; 0x4185ff
                while bar < 4 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41863a-0x41863d
                    if bars_on > 0 (signed)                  ; 0x418601-0x418603
                        if i32[ebp - 0x114 + bar * 4] > 0 (signed)     # bar_shares[bar] ; 0x418605-0x41860d
                            u32[ebp - 0x114 + bar * 4] = i32[ebp - 0x114 + bar * 4] / bars_on     # signed, rounds toward zero; quotient kept ; 0x41860f-0x418620
                        end
                    else
                        if u8[building + 0x1e + bar] != 0     # any bar in use, upgrade and endurium bars included ; 0x418622-0x418627
                            u32[ebp - 0x114 + bar * 4] = 100 / bars_in_use     # signed, rounds toward zero; quotient kept ; 0x418629-0x418632
                        end
                    end
                    bar = bar + 1                            ; 0x418639
                end
            end
            SendBuildingBarShares 0x445cb7(territory, building, address of bar_shares)     # command 25 ; 0x41863f-0x41864a
        end
        square = square + 1                                  ; 0x41864f
    end
    entry = u32[entry + 4]     # next entry                  ; 0x41865c-0x418662
end
# then one building per family 1 to 14 upgrades: the last one found already upgrading, else the first with an upgrade bar
i32 family = 1                                               ; 0x418673
while family < 15 (signed)     # tested at the end of each pass; the first pass always runs ; 0x4186c0-0x4186c3
    if u32[ebp - 0x50 + family * 4] != 0     # upgrade_building_by_family[family] ; 0x418678-0x41867d
        call 0x45f34c(address of bar_shares, 0, 16)     # C runtime memset: bar_shares cleared; cdecl ; 0x41867f-0x41868f
        u32[ebp - 0x114 + ComputerPlayerBuildingBarIndexOfKind 0x412e57(u32[ebp - 0x50 + family * 4], 17) * 4] = 100     # bar_shares[upgrade bar] ; 0x418692-0x41869d
        SendBuildingBarShares 0x445cb7(u32[ebp - 0x8c + family * 4], u32[ebp - 0x50 + family * 4], address of bar_shares)     # territory, building; command 25 ; 0x4186a8-0x4186ba
    end
    family = family + 1                                      ; 0x4186bf
end
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret     # eax is left as the last call or instruction left it ; 0x4186c5-0x4186cb
```
