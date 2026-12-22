# 0x41afa1 WarMinisterBarSharesSet
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41afa1 |
| Name | WarMinisterBarSharesSet |
| Range | 0x41afa1-0x41b376 981 sha256:854fe06fe8dce3cbb1c70118fda54a07945003405c4c290023190b3306519872 |
| System | 12 |
| File | 12_computer_players/0x41afa1_WarMinisterBarSharesSet.md |
| Status | written |
| Build order | 24 |
| Tracker | 621 |
| Rules | F33.15 |
| Arguments | stdcall ret 4; player:i32@[ebp+8] (player number of the computer player, 0 to 6) |
| Returns | none (eax is left as the last call left it) |
| Reads | 0x4b4d60:the colony's territory list ring, first entry (entry + 0 territory pointer, + 4 next entry; the address is used as a number, as the start and end of the walk); 0x476af8:u32 four 32-bit zeros copied as the starting shares (16 bytes); 0x4b4d08:i32 the colony's stock per resource (11 32-bit numbers, 0 credits to 10 art; read here: credits); 0x4b4d18:i32 the colony's iron stock (0x4b4d08 + 4 x 4); 0x4b4d1c:i32 the colony's steel stock (0x4b4d08 + 4 x 5); 0x4b4d20:i32 the colony's endurium stock (0x4b4d08 + 4 x 6); 0x4b4d24:i32 the colony's triidium stock (0x4b4d08 + 4 x 7); 0x4b4d44:i32 the colony's iron net change this turn (0x4b4d34 + 4 x 4); 0x4b4d4c:i32 the colony's endurium net change this turn (0x4b4d34 + 4 x 6); 0x4ed50c:player records of 0x25e bytes (the address is used as a number, for the record passed to 0x429d62); 0x4ed50e:i8 player records + 2 race; 0x4b8726:u16 race table row 21 riot threshold (working table 0x4b8600 + 14 x 21, 16-bit value per race); territory + 0x154 + 32 x square (ptr building anchored on square 0 to 35), + 0x27 (i8 morale); building + 7 (i8 square), + 0xe (i8 owning minister, 1 War), + 0x19 to + 0x1d (i8 bar shares, read back while sizing), + 0x1e to + 0x22 (u8 bar kind codes), + 0x23 (u8 unit type of queue place 0, 0 = empty) |
| Writes | building + 0x19 to + 0x1d (u8 bar shares of each War building: all set to 0 by memset, then the triidium and steel shares while they are sized, then all five through SendBuildingBarShares) |
| Random | none |
| Calls | 0x412e57 ComputerPlayerBuildingBarIndexOfKind; 0x45f34c; 0x429d62 BarOutputsOfBuilding; 0x445cb7 SendBuildingBarShares |
| Called by | 0x41ba63 WarMinisterOrders |
| Data | races.csv |
| Tests |  |

## What it does

For every War building of the colony (territory by territory along the ring 0x4b4d60, squares 0 to 35) it shares 100% among the bars and sends the shares with SendBuildingBarShares (command 25; bar 4 gets 100 minus bars 0 to 3): construction 100% if it has that bar; else upgrade 100% on the first War building of this call with an upgrade bar; then, while some is left, units 100% when units are queued (+0x23), culture 100% when the race has a riot threshold and the territory's morale is below 100, triidium and then steel sized against the endurium and iron stocks, trade gets what is left, and any rest goes to the first bar with a kind code. The triidium (steel) bar is sized only when credits are 100 or more or the triidium (steel) stock is below 20, and the endurium (iron) stock or its net change is not 0: it starts at half of what is left (sar, toward minus infinity) and steps by 1 with BarOutputsOfBuilding: up while its output is below the stock and the share is below what is left, ending 1 above the share whose output first reaches the stock; down while its output reaches the stock and the share is above 0, then back up by 1, ending at the highest share whose output is below the stock (at least 1).

## How it is used

Called once per call of 0x41ba63 (War minister's orders step) with the player number; the endurium and iron stocks are read once at the start, so every Factory is sized against the whole stock.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x68; push ebx; push esi; push edi ; 0x41afa1-0x41afa9
# locals: u32 shares[4] at [ebp-0x40] (the four shares SendBuildingBarShares sends); i32 outputs_a[5] at [ebp-0x54] and i32 outputs_b[5] at [ebp-0x68] (BarOutputsOfBuilding results)
# the code indexes shares by bar index 0 to 4: shares[4] is the stack slot [ebp-0x30], which also holds trade_bar
ptr entry = 0x4b4d60     # first entry of the colony's territory list ring (entry + 0 territory, + 4 next entry) ; 0x41afaa
u32 upgrade_given = 0     # set once one War building has had its upgrade bar set in this call ; 0x41afb1-0x41afb3
i32 endurium_target = i32[0x4b4d20]     # the colony's endurium stock, read once per call ; 0x41afb6-0x41afbb
i32 iron_target = i32[0x4b4d18]     # the colony's iron stock, read once per call ; 0x41afbe-0x41afc3
while entry != 0x4b4d60     # tested at the end of each pass; the first pass always runs ; 0x41b35f-0x41b367
    ptr territory = u32[entry + 0]                               ; 0x41afc6-0x41afcb
    i32 square = 0                                               ; 0x41afce-0x41afd0
    while square < 36 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41b34c-0x41b350
        ptr building = u32[territory + 0x154 + (square << 5)]     # square record + 0x14: building anchored on the square, 0 for none ; 0x41afd3-0x41afdc
        if building != 0 and sx8(i8[building + 0xe]) == 1     # owning minister 1 War ; 0x41afe3-0x41aff0
            shares[0], shares[1], shares[2], shares[3] = the four u32 at 0x476af8     # rep movsd of 4 32-bit numbers, all 0 ; 0x41aff6-0x41b003
            i32 construction_bar = ComputerPlayerBuildingBarIndexOfKind 0x412e57(building, 2)     # construction ; 0x41b005-0x41b00d
            i32 upgrade_bar = ComputerPlayerBuildingBarIndexOfKind 0x412e57(building, 0x11)     # upgrade ; 0x41b010-0x41b018
            i32 steel_bar = ComputerPlayerBuildingBarIndexOfKind 0x412e57(building, 9)     # steel ; 0x41b01b-0x41b023
            i32 triidium_bar = ComputerPlayerBuildingBarIndexOfKind 0x412e57(building, 0xa)     # triidium ; 0x41b025-0x41b02d
            i32 units_bar = ComputerPlayerBuildingBarIndexOfKind 0x412e57(building, 0xb)     # units ; 0x41b02f-0x41b037
            i32 culture_bar = ComputerPlayerBuildingBarIndexOfKind 0x412e57(building, 7)     # culture ; 0x41b03a-0x41b042
            i32 trade_bar = ComputerPlayerBuildingBarIndexOfKind 0x412e57(building, 0xe)     # trade; this 16-bit value is also shares[4] ; 0x41b045-0x41b04d
            call 0x45f34c(building + 0x19, 0, 5)     # memset: the building's five bar shares to 0 ; 0x41b050-0x41b05d
            i32 remaining = 100     # share % still to give out  ; 0x41b060
            if construction_bar != -1                            ; 0x41b067-0x41b06b
                shares[construction_bar] = 100                   ; 0x41b06d-0x41b070
                remaining = 0     # then jumps over the upgrade step ; 0x41b078-0x41b07d
            else
                if upgrade_bar != -1 and upgrade_given == 0      ; 0x41b07f-0x41b089
                    shares[upgrade_bar] = 100                    ; 0x41b08b-0x41b08e
                    upgrade_given = 1                            ; 0x41b096
                    remaining = 0                                ; 0x41b09d-0x41b09f
                end
            end
            if remaining != 0 and units_bar != -1 and u8[building + 0x23] != 0     # unit type of queue place 0: a unit is queued ; 0x41b0a2-0x41b0b2
                shares[units_bar] = remaining                    ; 0x41b0b4-0x41b0ba
                remaining = 0                                    ; 0x41b0be-0x41b0c0
            end
            if remaining != 0 and culture_bar != -1              ; 0x41b0c3-0x41b0cd
                i32 race = sx8(i8[0x4ed50e + argument 1 * 0x25e])     # player records + 2 race (argument 1 x 0x12f x 2) ; 0x41b0cf-0x41b0d6
                if u16[0x4b8726 + race * 2] != 0 and sx8(i8[territory + 0x27]) < 100 (signed)     # race table row 21 riot threshold not 0; territory morale ; 0x41b0de-0x41b0f3
                    shares[culture_bar] = remaining              ; 0x41b0f5-0x41b0fb
                    remaining = 0                                ; 0x41b0ff-0x41b101
                end
            end
            # triidium: when credits >= 100 or triidium < 20, and endurium is in stock or its net change is not 0
            if remaining != 0 and triidium_bar != -1 and (i32[0x4b4d08] >= 100 (signed) or i32[0x4b4d24] < 20 (signed)) and (i32[0x4b4d20] != 0 or i32[0x4b4d4c] != 0) ; 0x41b104-0x41b13d
                u8[building + 0x19 + triidium_bar] = trunc8(remaining >> 1)     # sar: rounds toward minus infinity ; 0x41b143-0x41b148
                BarOutputsOfBuilding 0x429d62(0x4ed50c + argument 1 * 0x25e, territory, sx8(i8[building + 7]), address of outputs_a, 0)     # player record; building + 7 square; actual output ; 0x41b14c-0x41b168
                if outputs_a[triidium_bar] < endurium_target (signed)     # raise the share ; 0x41b16d-0x41b174
                    while sx8(i8[building + 0x19 + triidium_bar]) < remaining (signed) and outputs_a[triidium_bar] < endurium_target (signed) ; 0x41b176, 0x41b19d-0x41b1b0
                        BarOutputsOfBuilding 0x429d62(0x4ed50c + argument 1 * 0x25e, territory, sx8(i8[building + 7]), address of outputs_a, 0)     # output of the share before the step ; 0x41b178-0x41b194
                        u8[building + 0x19 + triidium_bar] = trunc8(u8[building + 0x19 + triidium_bar] + 1) ; 0x41b199
                    end
                else
                    # lower the share
                    while i8[building + 0x19 + triidium_bar] > 0 (signed) and outputs_a[triidium_bar] >= endurium_target (signed) ; 0x41b1d7-0x41b1e5
                        BarOutputsOfBuilding 0x429d62(0x4ed50c + argument 1 * 0x25e, territory, sx8(i8[building + 7]), address of outputs_a, 0)     # output of the share before the step ; 0x41b1b2-0x41b1ce
                        u8[building + 0x19 + triidium_bar] = trunc8(u8[building + 0x19 + triidium_bar] - 1) ; 0x41b1d3
                    end
                    u8[building + 0x19 + triidium_bar] = trunc8(u8[building + 0x19 + triidium_bar] + 1) ; 0x41b1e7
                end
                remaining = remaining - sx8(i8[building + 0x19 + triidium_bar]) ; 0x41b1eb-0x41b1f0
                endurium_target = endurium_target - shares[triidium_bar]     # the old entry, 0: the target is never lowered ; 0x41b1f3-0x41b1f7
                shares[triidium_bar] = sx8(i8[building + 0x19 + triidium_bar]) ; 0x41b1fa-0x41b1ff
            end
            # steel: when credits >= 100 or steel < 20, and iron is in stock or its net change is not 0
            if remaining != 0 and steel_bar != -1 and (i32[0x4b4d08] >= 100 (signed) or i32[0x4b4d1c] < 20 (signed)) and (i32[0x4b4d18] != 0 or i32[0x4b4d44] != 0) ; 0x41b203-0x41b23c
                u8[building + 0x19 + steel_bar] = trunc8(remaining >> 1)     # sar: rounds toward minus infinity ; 0x41b242-0x41b247
                BarOutputsOfBuilding 0x429d62(0x4ed50c + argument 1 * 0x25e, territory, sx8(i8[building + 7]), address of outputs_b, 0)     # player record; building + 7 square; actual output ; 0x41b24b-0x41b267
                if outputs_b[steel_bar] < iron_target (signed)     # raise the share ; 0x41b26c-0x41b273
                    while sx8(i8[building + 0x19 + steel_bar]) < remaining (signed) and outputs_b[steel_bar] < iron_target (signed) ; 0x41b275, 0x41b29c-0x41b2af
                        BarOutputsOfBuilding 0x429d62(0x4ed50c + argument 1 * 0x25e, territory, sx8(i8[building + 7]), address of outputs_b, 0)     # output of the share before the step ; 0x41b277-0x41b293
                        u8[building + 0x19 + steel_bar] = trunc8(u8[building + 0x19 + steel_bar] + 1) ; 0x41b298
                    end
                else
                    # lower the share
                    while i8[building + 0x19 + steel_bar] > 0 (signed) and outputs_b[steel_bar] >= iron_target (signed) ; 0x41b2d6-0x41b2e4
                        BarOutputsOfBuilding 0x429d62(0x4ed50c + argument 1 * 0x25e, territory, sx8(i8[building + 7]), address of outputs_b, 0)     # output of the share before the step ; 0x41b2b1-0x41b2cd
                        u8[building + 0x19 + steel_bar] = trunc8(u8[building + 0x19 + steel_bar] - 1) ; 0x41b2d2
                    end
                    u8[building + 0x19 + steel_bar] = trunc8(u8[building + 0x19 + steel_bar] + 1) ; 0x41b2e6
                end
                remaining = remaining - sx8(i8[building + 0x19 + steel_bar]) ; 0x41b2ea-0x41b2ef
                iron_target = iron_target - shares[steel_bar]     # the old entry, 0: the target is never lowered ; 0x41b2f2-0x41b2f6
                shares[steel_bar] = sx8(i8[building + 0x19 + steel_bar]) ; 0x41b2f9-0x41b2fe
            end
            if remaining != 0 and trade_bar != -1                ; 0x41b302-0x41b30c
                shares[trade_bar] = remaining                    ; 0x41b30e-0x41b314
                remaining = 0                                    ; 0x41b318-0x41b31a
            end
            if remaining != 0                                    ; 0x41b31d-0x41b321
                i32 bar = 0                                      ; 0x41b323
                while bar < 5 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41b337-0x41b33a
                    if u8[building + 0x1e + bar] != 0     # the first bar with a kind code ; 0x41b325-0x41b32a
                        shares[bar] = sx16(trunc16(remaining))     # the rest goes to it ; 0x41b32c-0x41b330
                        break                                    ; 0x41b334
                    end
                    bar = bar + 1                                ; 0x41b336
                end
            end
            SendBuildingBarShares 0x445cb7(territory, building, address of shares)     # command 25: bars 0 to 3 from shares, bar 4 gets 100 minus their sum ; 0x41b33c-0x41b344
        end
        square = square + 1                                      ; 0x41b349
    end
    entry = u32[entry + 4]     # next entry of the ring          ; 0x41b356-0x41b35c
end
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4    ; 0x41b36d-0x41b373
```
