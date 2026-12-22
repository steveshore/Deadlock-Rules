# 0x4129a9 ComputerPlayerBuildingWithLargestWorkerGain
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4129a9 |
| Name | ComputerPlayerBuildingWithLargestWorkerGain |
| Range | 0x4129a9-0x412aa2 249 sha256:5e8ed5fad2ee8c56e93c1710ab6cd5fcd36e01cbb9a2a9bd769c0d76c8811508 |
| System | 12 |
| File | 12_computer_players/0x4129a9_ComputerPlayerBuildingWithLargestWorkerGain.md |
| Status | written |
| Build order | 2 |
| Tracker | 485 |
| Rules | F33.13 |
| Arguments | stdcall ret 0x10; player:i32@[ebp+8] (player number 0 to 6); kind:i32@[ebp+0xc] (bar kind code; both callers pass 0xc, food); slot:ptr@[ebp+0x10] (the minister's slot in the player record, its byte + 0 compared with the building's owning minister; 0 = buildings of any minister); list:ptr@[ebp+0x14] (an entry of the colony's territory list ring; walked once round) |
| Returns | ptr@eax the building record that gains the most output of that bar kind from one more worker (the first with the largest gain, but while the best gain is 0 any later one replaces it); 0 when no building qualifies |
| Reads | 0x4ed50c:player records, 0x25e bytes each, slots 0 to 6 (the address is used as a number: the player record passed on); list entries: + 0 (ptr territory), + 4 (ptr next entry); territory+0x154+32 x square:ptr building on each of the 36 squares (0 for none); slot + 0 (u8 minister number); building + 2 (u8 flags, 0x4 switched on), + 0xe (u8 owning minister number), + 0x12 (u16 tried mark, set by the callers), + 0x18 (i8 workers) |
| Writes | none |
| Random | none |
| Calls | 0x4280c8 WorkerLimitOfBuilding; 0x412e57 ComputerPlayerBuildingBarIndexOfKind; 0x429f55 LaborMinisterBarOutputWithWorkers |
| Called by | 0x41468f ComputerPlayerFarmsStaffUntilFoodNeedCovered; 0x418f43 LaborMinisterBuildingsStaff |
| Data | none |
| Tests |  |

## What it does

Over every square of the territories on the list ring, takes each switched-on building (of the given minister when a slot is given) that has room for one more worker (WorkerLimitOfBuilding 0x4280c8 above its workers), is not marked tried (+ 0x12 = 0) and has a bar of the kind asked for (0x412e57), and works out the gain of one more worker: LaborMinisterBarOutputWithWorkers 0x429f55 with workers + 1 less the same with the present workers (the difference wraps at 32 bits). It returns the building with the largest gain (signed comparison; the first one wins a tie), except that while the best gain so far is 0 any later qualifying building replaces it, even with a gain of 0 or below.

## How it is used

The Labor minister's staffing 0x418f43 passes its slot and food (12), and gives the chosen farm one worker (0x428741); 0x41468f passes slot 0 and its own bar kind (12 from its callers 0x4148cb and 0x4164d0), so any minister's building counts there.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x14; push ebx; push esi; push edi ; 0x4129a9-0x4129b1
ptr slot = argument 3     # the minister's slot in the player record, or 0 for any owner; its byte + 0 is the minister number ; 0x4129b2
ptr first_entry = argument 4     # the colony's territory list ring (entries: + 0 territory, + 4 next entry); kept at [ebp - 4] ; 0x4129b5-0x4129b8
ptr best_building = 0     # kept at [ebp - 0xc]                  ; 0x4129bb-0x4129bd
i32 best_gain = 0     # kept at [ebp - 0x14]                     ; 0x4129c0-0x4129c2
while argument 4 != first_entry     # argument 4 walks the ring; tested at the end of each pass; the first pass always runs ; 0x412a8a-0x412a90
    ptr territory = u32[argument 4 + 0]     # kept at [ebp - 8]  ; 0x4129c5-0x4129ca
    i32 square = 0                                               ; 0x4129cd
    while square < 36 (signed)     # tested at the end of each pass; the first pass always runs ; 0x412a78-0x412a7b
        ptr building = u32[territory + 0x154 + square * 32]     # building on the square, 0 for none (shift by 5 wraps) ; 0x4129cf-0x4129d7
        if building != 0                                         ; 0x4129de-0x4129e0
            if slot == 0 or u8[building + 0xe] == u8[slot + 0]     # owning minister number: any when no slot is given ; 0x4129e6-0x4129ef
                if (u8[building + 2] & 4) != 0     # switched on ; 0x4129f5-0x4129f9
                    if WorkerLimitOfBuilding 0x4280c8(building) > sx8(i8[building + 0x18]) (signed)     # room for one more worker ; 0x4129fb-0x412a07
                        if u16[building + 0x12] == 0     # not marked as tried by the callers ; 0x412a09-0x412a0e
                            i32 bar = ComputerPlayerBuildingBarIndexOfKind 0x412e57(building, argument 2)     # bar 0 to 4 of the kind asked for, or -1; kept at [ebp - 0x10] ; 0x412a10-0x412a19
                            if bar != -1                         ; 0x412a1c-0x412a20
                                i32 output_with_one_more = LaborMinisterBarOutputWithWorkers 0x429f55(0x4ed50c + argument 1 * 0x25e, territory, square, bar, sx8(i8[building + 0x18]) + 1)     # player record of argument 1 (product signed, lower 32 bits kept) ; 0x412a22-0x412a3d
                                push output_with_one_more        ; 0x412a42
                                i32 output_now = LaborMinisterBarOutputWithWorkers 0x429f55(0x4ed50c + argument 1 * 0x25e, territory, square, bar, sx8(i8[building + 0x18])) ; 0x412a43-0x412a5d
                                pop output_with_one_more         ; 0x412a62
                                i32 gain = output_with_one_more - output_now     # xchg puts the two outputs in this order; wraps ; 0x412a63-0x412a64
                                if gain > best_gain (signed) or best_gain == 0     # while the best gain is 0, any later building replaces it ; 0x412a66-0x412a6f
                                    best_gain = gain             ; 0x412a71
                                    best_building = building     ; 0x412a74
                                end
                            end
                        end
                    end
                end
            end
        end
        square = square + 1                                      ; 0x412a77
    end
    argument 4 = u32[argument 4 + 4]     # next entry            ; 0x412a81-0x412a87
end
return best_building     # 0 when no building qualified          ; 0x412a96
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0x10 ; 0x412a99-0x412a9f
```
