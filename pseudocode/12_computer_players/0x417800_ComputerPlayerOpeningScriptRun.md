# 0x417800 ComputerPlayerOpeningScriptRun
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x417800 |
| Name | ComputerPlayerOpeningScriptRun |
| Range | 0x417800-0x417c5b 1115 sha256:f17e5ef948e9a1de8f83afdb3bb08c7cce19fd64b220ebd54cfed0c85d3b5517 |
| System | 12 |
| File | 12_computer_players/0x417800_ComputerPlayerOpeningScriptRun.md |
| Status | written |
| Build order | 30 |
| Tracker | 569 |
| Rules | F33.16 |
| Arguments | stdcall ret 4; player:i32@[ebp+8] (player number 0 to 6; every caller pushes its player in ebx) |
| Returns | i32@eax the player's opening script running flag after this turn's entries: 1 while the script still runs (the caller then skips to its late steps), 0 once it has ended or when none runs |
| Reads | 0x4b56fc:i32 opening script running flag per player, 7; 0x4b56c4:u32 opening script position per player, 7 (address of the current 12-byte script entry); script entry + 0 to + 11:i8 operation b0 and arguments b1 to b9 (bytes 10 and 11 read after a fourth pair of operation 2, not used); 0x4ed50c:player records, 0x25e bytes each (the address is used as a number): player + 0x6 (i16 home territory number), + 0xc (i32 credits), + 0x5a + 0x56 x minister + 0x0 (u8 minister slot position); 0x4b4d60:address colony's territory list ring, first entry (the address is passed as a number); 0x4768e4:u32 four zero shares copied as the starting bar shares of operation 2 (16 bytes); 0x4781e8:i32 Skirineen purchase price by resource (11 entries); 0x4f241e:territory records, 0x6ce bytes each (the address is used as a number): territory + 0x1a (i16 territory number), + 0x3a + 4 x resource (i32 stock); building + 0x5:i8 family (13 housing) |
| Writes | 0x4b56c4:u32 opening script position per player, 7 (+ 12 after each entry that leaves the script running); 0x4b56fc:i32 opening script running flag per player, 7 (0 when an entry fails or the script ends); building + 0xe:u8 owning minister (operation 0, the new building) |
| Random | none |
| Calls | 0x4176bd ComputerPlayerBuildingSiteChoose; 0x4457ff SendBuildingStart; 0x417676 ComputerPlayerBuildingOfTypeFind; 0x428741 ComputerPlayerBuildingIdleWorkerFromHousingAdd; 0x416bb5 ComputerPlayerColonistMoveSourceFind; 0x445dd5 SendMoveColonistsBetweenTerritories; 0x412e57 ComputerPlayerBuildingBarIndexOfKind; 0x445cb7 SendBuildingBarShares; 0x417628 ComputerPlayerFinishedBuildingOfTypeFind; 0x445b6b SendQueueUnit; 0x41bc04 ComputerTaskForceExpandForPurposeRequest; 0x41cec4 ComputerTaskForceCreate; 0x445e48 SendResearchChoice; 0x445e95 SendColonyTaxLevel; 0x446234 SendSkirineenResourceTrade; 0x427a34 SkirineenMercenaryPrice; 0x44628f SendSkirineenMercenaryPurchase; 0x41d000 ComputerTaskForcesActionsRun |
| Called by | 0x411652 SenatorBobTurn; 0x411957 WilliamTheCoolTurn; 0x411b81 PsychoPsusieTurn; 0x411d33 SpyderTheSpoilerTurn; 0x411f14 TechademusTurn |
| Data | computer_players.json#tables.opening_script_operations; computer_players.json#tables.bob_opening_script; computer_players.json#tables.race_opening_scripts; computer_players.json#tables.not_tables; formula_tables.json#tables.skirineen_purchase_price |
| Tests | T3-0x417800-01 |

## What it does

While the player's opening script runs and no end-of-turn entry has been met, carries out the current 12-byte entry (operation byte 0: 0 start a building for a minister, 1 add workers, 2 set production bars, 3 queue a unit, 4 Expand task force, 5 new task force, 6 research, 7 tax level, 8 Skirineen resource trade, 9 buy a mercenary, 10 end of turn, 11 or any other value end of script) and moves to the next entry when the script is still running; any failure clears the running flag for good without moving on. If the script is still running afterwards it runs the task forces' actions (0x41d000) and returns the flag, 1, so the personality's turn skips to its late steps.

## How it is used

Each of the five personality turn routines calls it once a turn after its extra defenses and jumps to its late steps when it returns non-zero; the script and the flag are set at the start of the game by ComputerPlayerRaceOpeningScriptChoose 0x417774 or by Senator Bob's setup (0x470814). Draw order: no draws of its own. First the script steps of the turn in their order, of which only the Skirineen deals draw, through the map redraw MapAreaRedraw 0x425168 (first generator, as its file says): a resource trade 0x446234 > 0x426620 always redraws (0x42667c), a mercenary 0x44628f > 0x427fc0 only in the world view (0x4280a5); then, last and only while the script goes on (0x417c3b), the task-force actions of ComputerTaskForcesActionsRun 0x41d000 (0x417c46), phase by phase in the order the files of 0x41d000 and 0x41ef29 give. The other commands and their messages 52 and 73 draw nothing; SendCommand 0x446945 draws nothing itself and returns at once outside a network game (0x44694f); in a network game, while the network library's test (pointer 0x574964) gives 0 for a computer player, it pumps messages and applies received commands (0x44696b, 0x446976), which draw as the file of the command receiver 0x44717a says.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x34; push ebx; push esi; push edi ; 0x417800-0x417808
i32 player = argument 1     # player number 0 to 6 (ebx)         ; 0x417809
i32 turn_ended = 0     # set by operation 10 (local_0x14)       ; 0x41780c-0x41780e
ptr player_record = player * 0x25e + 0x4ed50c     # player records (signed product, lower 32 bits kept; local_0x4) ; 0x417811-0x41781d
while i32[0x4b56fc + player * 4] != 0 and turn_ended == 0     # opening script running flag; tested first: the jump at 0x417820 enters at the test ; 0x417820, 0x417c27-0x417c35
    ptr entry = u32[0x4b56c4 + player * 4]     # opening script position: the current 12-byte entry (esi) ; 0x417825
    i32 operation = sx8(i8[entry + 0x0])                         ; 0x41782c
    switch operation through jump table 0x41783f; above 11 (unsigned, so also any negative byte) takes case 11     # cases from d.sh func ; 0x41782f-0x417838
    # table 0x41783f, 48 bytes (jump)
    # case 0: start building type b1 for minister b2, purpose b3
    case 0: ptr minister_slot = sx8(i8[entry + 0x2]) * 0x56 + player_record + 0x5a     # minister slot b2 (signed product, lower 32 bits kept; edi) ; 0x41786f-0x417879
        ptr territory = ComputerPlayerBuildingSiteChoose 0x4176bd(sx8(i8[entry + 0x1]), sx8(i8[entry + 0x3]), 0x4b4d60, address of i32 square, -1)     # type b1, purpose b3, colony territory list, square out (local_0x10), any continent; territory in local_0x8 ; 0x41787c-0x417896
        if territory != 0                                        ; 0x417899-0x41789b
            ptr building = SendBuildingStart 0x4457ff(territory, sx8(i8[entry + 0x1]), square)     # local_0xc ; 0x41789d-0x4178ad
            if building != 0                                     ; 0x4178b0-0x4178b2
                u8[building + 0xe] = u8[minister_slot + 0x0]     # owning minister = the slot's position byte (b2 once 0x412de5 has set the slots) ; 0x4178b4-0x4178b9
                break                                            ; 0x4178bc
            end
            i32[0x4b56fc + player * 4] = 0     # building not started: the script ends ; 0x4178c1-0x4178c3
            break                                                ; 0x4178ca
        end
        i32[0x4b56fc + player * 4] = 0     # no site: the script ends ; 0x4178cf-0x4178d1
        break                                                    ; 0x4178d8
    # case 1: add b2 workers to the colony's first building of type b1
    case 1: i32 workers_left = sx8(i8[entry + 0x2])     # b2 (local_0x18) ; 0x4178dd-0x4178e1
        building = ComputerPlayerBuildingOfTypeFind 0x417676(sx8(i8[entry + 0x1]), 0x4b4d60, address of territory)     # finished or not; territory (local_0x8) receives the building's territory ; 0x4178e4-0x4178f7
        if building != 0                                         ; 0x4178fa-0x4178fe
            if workers_left != 0                                 ; 0x417904-0x417908
                while placed != 0 and workers_left != 0     # placed (i32, edi) is set at the top of each pass; tested at the end of each pass; the first pass always runs ; 0x41796f-0x417977
                    i32 placed = 0                               ; 0x41790a
                    if ComputerPlayerBuildingIdleWorkerFromHousingAdd 0x428741(territory, building) != 0 ; 0x41790c-0x417919
                        placed = 1                               ; 0x41791b
                        workers_left = workers_left - 1     # then goes to the loop test ; 0x417920-0x417923
                    else
                        if i32[player_record + 0xc] >= 25 (signed)     # credits ; 0x417925-0x41792c
                            ptr source = ComputerPlayerColonistMoveSourceFind 0x416bb5(player, territory, 0x4b4d60)     # local_0x1c ; 0x41792e-0x41793c
                            if source != 0                       ; 0x41793f-0x417943
                                if SendMoveColonistsBetweenTerritories 0x445dd5(source, territory, 100, 0) != 0     # 100 colonists, re-staffed by 0x42836a ; 0x417945-0x417956
                                    if ComputerPlayerBuildingIdleWorkerFromHousingAdd 0x428741(territory, building) != 0 ; 0x417958-0x417965
                                        placed = 1               ; 0x417967
                                        workers_left = workers_left - 1 ; 0x41796c
                                    end
                                end
                            end
                        end
                    end
                end
            end
            if workers_left != 0 and sx8(i8[building + 0x5]) != 13     # workers left unplaced in a building whose family is not 13 (housing) ; 0x417979-0x41798d
                i32[0x4b56fc + player * 4] = 0     # the script ends ; 0x417993-0x417995
            end
            break     # the two tests above also jump straight to the step after the switch ; 0x41799c
        end
        i32[0x4b56fc + player * 4] = 0     # no building of the type: the script ends ; 0x4179a1-0x4179a3
        break                                                    ; 0x4179aa
    # case 2: set the bars of the colony's first building of type b1 from up to four (bar kind, share) pairs
    case 2: building = ComputerPlayerBuildingOfTypeFind 0x417676(sx8(i8[entry + 0x1]), 0x4b4d60, address of territory)     # finished or not ; 0x4179af-0x4179c2
        if building != 0                                         ; 0x4179c5-0x4179c9
            i32 pair_offset = 0     # edi                        ; 0x4179cf
            i32 bar_kind = sx8(i8[entry + pair_offset + 0x2])     # local_0x20 ; 0x4179d1-0x4179d6
            i32 share = sx8(i8[entry + pair_offset + 0x3])     # local_0x24 ; 0x4179d9-0x4179de
            u32 shares[4] = the four numbers at 0x4768e4     # all 0; rep movsd of 16 bytes into local_0x34, esi and edi saved and restored around it ; 0x4179e1-0x4179f3
            while bar_kind != 0 and pair_offset < 8 (signed)     # tested first: the jump at 0x4179f4 enters at the test ; 0x4179f4, 0x417a2b-0x417a34
                i32 bar_index = ComputerPlayerBuildingBarIndexOfKind 0x412e57(building, bar_kind)     # 0 to 4, or -1 ; 0x4179f6-0x4179fc
                if bar_index == -1                               ; 0x417a01-0x417a04
                    i32[0x4b56fc + player * 4] = 0     # the building has no bar of the kind: the script ends ; 0x417a06-0x417a08
                    break     # leaves the while loop, to the flag test below ; 0x417a0f
                end
                u32[ebp - 0x34 + bar_index * 4] = share     # shares[bar_index]; a bar index of 4 lands on local_0x24 (share itself), outside the four shares sent ; 0x417a11-0x417a14
                pair_offset = pair_offset + 2                    ; 0x417a18
                bar_kind = sx8(i8[entry + pair_offset + 0x2])     # after the fourth pair this reads byte 10 ; 0x417a1b-0x417a20
                share = sx8(i8[entry + pair_offset + 0x3])     # after the fourth pair this reads byte 11 ; 0x417a23-0x417a28
            end
            if i32[0x4b56fc + player * 4] != 0                   ; 0x417a36-0x417a3e
                SendBuildingBarShares 0x445cb7(territory, building, address of shares)     # result not tested ; 0x417a44-0x417a4e
            end
            break                                                ; 0x417a53
        end
        i32[0x4b56fc + player * 4] = 0     # no building of the type: the script ends ; 0x417a58-0x417a5a
        break                                                    ; 0x417a61
    # case 3: queue unit type b2 at the colony's first finished building of type b1
    case 3: building = ComputerPlayerFinishedBuildingOfTypeFind 0x417628(sx8(i8[entry + 0x1]), 0x4b4d60, address of territory) ; 0x417a66-0x417a79
        if building != 0                                         ; 0x417a7c-0x417a80
            if SendQueueUnit 0x445b6b(territory, player_record, building, sx8(i8[entry + 0x2])) != 0     # -1 not queued, or a payment result ; 0x417a82-0x417a97
                i32[0x4b56fc + player * 4] = 0     # the script ends ; 0x417a9d-0x417a9f
            end
            break                                                ; 0x417aa6
        end
        i32[0x4b56fc + player * 4] = 0     # no finished building of the type: the script ends ; 0x417aab-0x417aad
        break                                                    ; 0x417ab4
    # case 4: Expand task force for purpose b2 with lowest score b3
    case 4: if ComputerTaskForceExpandForPurposeRequest 0x41bc04(player, 1, sx8(i8[entry + 0x2]), sx8(i8[entry + 0x3])) == 0     # minister 1 (War) ; 0x417ab9-0x417acd
            i32[0x4b56fc + player * 4] = 0     # the script ends ; 0x417ad3-0x417ad5
        end
        break                                                    ; 0x417adc
    # case 5: new task force of kind b2
    case 5: if ComputerTaskForceCreate 0x41cec4(player, -1, -1, 0, sx8(i8[entry + 0x2]), 100) == 0     # no region, no enemy, no destination, weight 100 ; 0x417ae1-0x417af6
            i32[0x4b56fc + player * 4] = 0     # the script ends ; 0x417afc-0x417afe
        end
        break                                                    ; 0x417b05
    # case 6: research technology b2
    case 6: SendResearchChoice 0x445e48(player, sx8(i8[entry + 0x2])) ; 0x417b0a-0x417b10
        break                                                    ; 0x417b15
    # case 7: tax level b2
    case 7: SendColonyTaxLevel 0x445e95(player, sx8(i8[entry + 0x2])) ; 0x417b1a-0x417b20
        break                                                    ; 0x417b25
    # case 8: Skirineen trade of resource b2, amount b3, at the home territory
    case 8: ptr home_territory = sx16(i16[player_record + 0x6]) * 0x6ce + 0x4f241e     # territory records (signed product, lower 32 bits kept; local_0x8) ; 0x417b2a-0x417b3d
        if i8[entry + 0x3] < 0 (signed)     # a sale of -b3 units ; 0x417b40-0x417b44
            if i32[home_territory + 0x3a + sx8(i8[entry + 0x2]) * 4] >= sx8(i8[entry + 0x3]) (signed)     # the stock against the negative b3 ; 0x417b46-0x417b57
                SendSkirineenResourceTrade 0x446234(player_record, sx8(i8[entry + 0x2]), sx8(i8[entry + 0x3]), sx16(i16[home_territory + 0x1a]))     # territory number; result not tested ; 0x417b59-0x417b6e
                break                                            ; 0x417b73
            end
            i32[0x4b56fc + player * 4] = 0     # the script ends ; 0x417b78-0x417b7a
            break                                                ; 0x417b81
        end
        i32 cost = lower32(sx8(i8[entry + 0x3]) * i32[0x4781e8 + sx8(i8[entry + 0x2]) * 4])     # Skirineen purchase price by resource; one-operand imul, signed 64-bit product, lower 32 bits kept (edx gets the upper 32) ; 0x417b86-0x417b8e
        if cost <= i32[player_record + 0xc] (signed)     # credits ; 0x417b95-0x417b9b
            SendSkirineenResourceTrade 0x446234(player_record, sx8(i8[entry + 0x2]), sx8(i8[entry + 0x3]), sx16(i16[home_territory + 0x1a]))     # result not tested ; 0x417b9d-0x417bb2
            break                                                ; 0x417bb7
        end
        i32[0x4b56fc + player * 4] = 0     # too few credits: the script ends ; 0x417bb9-0x417bbb
        break                                                    ; 0x417bc2
    # case 9: buy mercenary offer b2
    case 9: i32 price = SkirineenMercenaryPrice 0x427a34(player_record, sx8(i8[entry + 0x2])) ; 0x417bc4-0x417bcc
        if price <= i32[player_record + 0xc] (signed)     # credits ; 0x417bd1-0x417bd7
            SendSkirineenMercenaryPurchase 0x44628f(player_record, sx8(i8[entry + 0x2]), sx16(i16[player_record + 0x6]))     # landing at the home territory number; result not tested ; 0x417bd9-0x417be9
            break                                                ; 0x417bee
        end
        i32[0x4b56fc + player * 4] = 0     # too few credits: the script ends ; 0x417bf0-0x417bf2
        break                                                    ; 0x417bf9
    # case 10: end of this turn
    case 10: turn_ended = 1                                           ; 0x417bfb
        break                                                    ; 0x417c02
    # case 11: end of the script (also any operation above 11 or below 0)
    case 11: i32[0x4b56fc + player * 4] = 0                           ; 0x417c04-0x417c06
    end
    if i32[0x4b56fc + player * 4] != 0                           ; 0x417c0d-0x417c15
        u32[0x4b56c4 + player * 4] = u32[0x4b56c4 + player * 4] + 12     # next entry, also after operation 10; then goes to the loop test ; 0x417c17-0x417c1f
    else
        i32 unused_operation = sx8(i8[entry + 0x0])     # read again and compared with 11; nothing uses the result ; 0x417c21-0x417c24
    end
end
if i32[0x4b56fc + player * 4] != 0                               ; 0x417c3b-0x417c43
    ComputerTaskForcesActionsRun 0x41d000(player)               ; 0x417c45-0x417c46
end
return i32[0x4b56fc + player * 4]     # the running flag: 1 while the script runs, 0 once it has ended ; 0x417c4b
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4  ; 0x417c52-0x417c58
```
