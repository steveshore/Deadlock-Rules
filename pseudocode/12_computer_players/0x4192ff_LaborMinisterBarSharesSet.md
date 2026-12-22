# 0x4192ff LaborMinisterBarSharesSet
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4192ff |
| Name | LaborMinisterBarSharesSet |
| Range | 0x4192ff-0x41956d 622 sha256:80877f3991c487e4cd88045639dc33787ad9e06543f6d4398f98eeef372caead |
| System | 12 |
| File | 12_computer_players/0x4192ff_LaborMinisterBarSharesSet.md |
| Status | written |
| Build order | 24 |
| Tracker | 598 |
| Rules | F33.13 |
| Arguments | cdecl; none (no argument is read; the caller 0x41970e pushes none) |
| Returns | none (eax is left as the last call left it) |
| Reads | 0x4b4d60:the colony's territory list ring, first entry (10-byte entries: + 0 territory pointer, + 4 next entry; the address is used as a number, the start and end of the walk); 0x4b4cec:i32 colony stats + 4 colonists (stats block 0x4b4ce8); 0x4b4d0c:i32 the colony's stock of resource 1 Food (0x4b4d08 + 4 x 1, the colony's stock per resource); entry + 0 (ptr territory), + 4 (ptr next entry); territory + 0x154 + 32 x square (ptr building anchored on each of the 36 squares, 0 for none); building + 0x5 (i8 family: 1 farm, 6 culture building), + 0xe (i8 owning minister number, 5 Labor), + 0x19 + bar (i8 share % of the bar), + 0x1e + bar (i8 bar kind codes of bars 0 to 3) |
| Writes | none (only its own stack: four 32-bit bar shares at [ebp-0x34], sent with SendBuildingBarShares 0x445cb7, which sets the building's shares) |
| Random | none |
| Calls | 0x412e57 ComputerPlayerBuildingBarIndexOfKind; 0x45f34c; 0x445cb7 SendBuildingBarShares |
| Called by | 0x41970e LaborMinisterFollowUp |
| Data | none |
| Tests |  |

## What it does

Sets the bar shares of every building the Labor minister owns in the colony's territories and sends them (command 25): construction 100 when it has a construction bar; else with an upgrade bar, food 100 on a farm, culture 100 on a culture building, upgrade 100 on any other; else food 100 on a farm, culture 100 on a culture building, and 100 / n (rounded toward zero) on each of the n bars 0 to 3 of any other. A farm or culture building whose upgrade share is already 100 keeps upgrade 100; then, in each territory with at least 2 Labor culture buildings without a construction bar, one culture building (the last already upgrading, else the first with an upgrade bar) and, after all territories, one farm (the last already upgrading, or the last found while colonists / 100 < Food stock, or the first) are sent again with upgrade 100 and every other bar 0.

## How it is used

Called once a turn by the Labor follow-up 0x41970e, after the staffing 0x418f43 and before the short-of-food mark 0x4b58c8 (F33.13 .310844).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x34; push ebx; push esi; push edi ; 0x4192ff-0x419307
ptr entry = 0x4b4d60     # local_0x4: first entry of the colony's territory list ring (10-byte entries: + 0 territory, + 4 next entry) ; 0x419308
i32 farm_count = 0     # local_0x20: Labor farms with an upgrade bar met so far, over the whole colony ; 0x41930f-0x419311
ptr farm_candidate = 0     # local_0x10: the farm to upgrade at the end (its territory goes in farm_candidate_territory, local_0xc) ; 0x419314-0x419316
# u32 shares[4] at [ebp - 0x34] (local_0x34): the bar shares % of bars 0 to 3 sent with each building; an index of -1 would write [ebp - 0x38], the saved ebx
while entry != 0x4b4d60     # tested at the end of each pass; the first pass always runs ; 0x419521-0x419529
    ptr territory = u32[entry + 0]     # local_0x8               ; 0x419319-0x41931e
    i32 culture_count = 0     # local_0x1c: Labor culture buildings in the territory without a construction bar ; 0x419321-0x419323
    i32 culture_upgrade_count = 0     # local_0x18: Labor culture buildings in the territory with an upgrade bar ; 0x419326
    ptr culture_candidate = 0     # local_0x14: the culture building of the territory to upgrade ; 0x419329-0x41932b
    i32 square = 0     # local_0x24                              ; 0x41932e-0x419330
    while square < 36 (signed)     # tested at the end of each pass; the first pass always runs ; 0x4194d1-0x4194d5
        ptr building = u32[territory + 0x154 + square * 32]     # building anchored on the square, 0 for none (shift by 5 wraps) ; 0x419333-0x41933c
        if building != 0 and sx8(i8[building + 0xe]) == 5     # owned by the Labor minister (minister number 5) ; 0x419343-0x419352
            i32 construction_bar = ComputerPlayerBuildingBarIndexOfKind 0x412e57(building, 2)     # bar code 2 construction; -1 for none ; 0x419358-0x419360
            i32 upgrade_bar = ComputerPlayerBuildingBarIndexOfKind 0x412e57(building, 0x11)     # bar code 17 upgrade; -1 for none ; 0x419362-0x41936a
            call 0x45f34c(address of shares, 0, 16)     # C runtime memset: shares[0 to 3] = 0; cdecl ; 0x41936c-0x419379
            if sx8(i8[building + 0x5]) == 6 and construction_bar == -1, culture_count = culture_count + 1     # family 6 culture building ; 0x41937c-0x41938a
            if construction_bar != -1                            ; 0x41938d-0x419390
                shares[construction_bar] = 100     # u32[ebp - 0x34 + construction_bar * 4]; then to the send ; 0x419392-0x41939a
            else if upgrade_bar != -1                            ; 0x41939f-0x4193a2
                if sx8(i8[building + 0x5]) == 1     # family 1 farm ; 0x4193a8-0x4193ad
                    if sx8(i8[building + 0x19 + upgrade_bar]) == 100     # its upgrade bar share is already 100 ; 0x4193af-0x4193b7
                        shares[upgrade_bar] = 100                ; 0x4193b9
                        farm_candidate = building                ; 0x4193c1
                        ptr farm_candidate_territory = territory     # local_0xc ; 0x4193c4-0x4193ca
                    else
                        # the first such farm, or a later one while colonists / 100 < the colony's Food stock
                        if farm_count == 0 or i32[0x4b4cec] / 100 < i32[0x4b4d0c] (signed; the division rounds toward zero, the quotient is kept)     # 0x4b4cec colony stats + 4 colonists; 0x4b4d0c the colony's stock of resource 1 Food ; 0x4193cc-0x4193e5
                            farm_candidate = building            ; 0x4193e7
                            farm_candidate_territory = territory ; 0x4193ea-0x4193ed
                        end
                        shares[upgrade_bar] = 0                  ; 0x4193f0-0x4193f2
                        shares[ComputerPlayerBuildingBarIndexOfKind 0x412e57(building, 0xc)] = 100     # bar code 12 food ; 0x4193f6-0x4193fe
                    end
                    farm_count = farm_count + 1     # then to the send ; 0x419406-0x419409
                else if sx8(i8[building + 0x5]) == 6     # family 6 culture building ; 0x41940e-0x419415
                    if sx8(i8[building + 0x19 + upgrade_bar]) == 100     # its upgrade bar share is already 100 ; 0x419417-0x41941f
                        shares[upgrade_bar] = 100                ; 0x419421
                        culture_candidate = building             ; 0x419429-0x41942c
                    else
                        if culture_upgrade_count == 0, culture_candidate = building     # the territory's first one ; 0x41942e-0x419434
                        shares[upgrade_bar] = 0                  ; 0x419437-0x419439
                        shares[ComputerPlayerBuildingBarIndexOfKind 0x412e57(building, 7)] = 100     # bar code 7 culture ; 0x41943d-0x419445
                    end
                    culture_upgrade_count = culture_upgrade_count + 1     # then to the send ; 0x41944d-0x419450
                else
                    shares[upgrade_bar] = 100     # then to the send ; 0x419452-0x41945a
                end
            else
                if sx8(i8[building + 0x5]) == 1     # family 1 farm ; 0x41945c-0x419461
                    shares[ComputerPlayerBuildingBarIndexOfKind 0x412e57(building, 0xc)] = 100     # bar code 12 food; then to the send ; 0x419463-0x419473
                else if sx8(i8[building + 0x5]) == 6     # family 6 culture building ; 0x419475-0x41947c
                    shares[ComputerPlayerBuildingBarIndexOfKind 0x412e57(building, 7)] = 100     # bar code 7 culture; then to the send ; 0x41947e-0x41948e
                else
                    i32 bar_count = 0                            ; 0x419490
                    i32 bar = 0                                  ; 0x419492
                    while bar < 4 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41949f-0x4194a2
                        if sx8(i8[building + 0x1e + bar]) != 0, bar_count = bar_count + 1     # bar kind code: the bar exists ; 0x419494-0x41949d
                        bar = bar + 1                            ; 0x41949e
                    end
                    bar = 0                                      ; 0x4194a4
                    while bar < 4 (signed)     # tested at the end of each pass; the first pass always runs ; 0x4194bc-0x4194bf
                        if sx8(i8[building + 0x1e + bar]) != 0     # bar_count is at least 1 here ; 0x4194a6-0x4194ad
                            shares[bar] = 100 / bar_count     # signed, rounds toward zero, the quotient is kept ; 0x4194af-0x4194b7
                        end
                        bar = bar + 1                            ; 0x4194bb
                    end
                end
            end
            SendBuildingBarShares 0x445cb7(territory, building, address of shares)     # command 25 ; 0x4194c1-0x4194c9
        end
        square = square + 1                                      ; 0x4194ce
    end
    if culture_count >= 2 (signed) and culture_candidate != 0    ; 0x4194db-0x4194e5
        call 0x45f34c(address of shares, 0, 16)     # C runtime memset: shares[0 to 3] = 0; cdecl ; 0x4194e7-0x4194f4
        shares[ComputerPlayerBuildingBarIndexOfKind 0x412e57(culture_candidate, 0x11)] = 100     # upgrade 100, every other bar 0 ; 0x4194f7-0x419501
        SendBuildingBarShares 0x445cb7(territory, culture_candidate, address of shares)     # command 25 ; 0x419509-0x419513
    end
    entry = u32[entry + 4]     # next entry                      ; 0x419518-0x41951e
end
if farm_candidate != 0                                           ; 0x41952f-0x419533
    call 0x45f34c(address of shares, 0, 16)     # C runtime memset: shares[0 to 3] = 0; cdecl ; 0x419535-0x419542
    shares[ComputerPlayerBuildingBarIndexOfKind 0x412e57(farm_candidate, 0x11)] = 100     # upgrade 100, every other bar 0 ; 0x419545-0x41954f
    SendBuildingBarShares 0x445cb7(farm_candidate_territory, farm_candidate, address of shares)     # command 25 ; 0x419557-0x419561
end
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret     # eax is left as the last call left it ; 0x419566-0x41956c
```
