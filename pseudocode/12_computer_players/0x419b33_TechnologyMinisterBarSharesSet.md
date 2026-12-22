# 0x419b33 TechnologyMinisterBarSharesSet
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x419b33 |
| Name | TechnologyMinisterBarSharesSet |
| Range | 0x419b33-0x419d08 469 sha256:cd6efa1b3a9f6ad235d882440233953b7846af5dd57923ac36809c1fe97808d4 |
| System | 12 |
| File | 12_computer_players/0x419b33_TechnologyMinisterBarSharesSet.md |
| Status | written |
| Build order | 24 |
| Tracker | 609 |
| Rules | F33.14 |
| Arguments | stdcall ret 4; player:i32@[ebp+8] (player number; never read) |
| Returns | none (eax is left as the last callee left it; the caller 0x419eb9 does not read it) |
| Reads | 0x4b4d60:the colony's territory list ring, first entry (10-byte entries: + 0 territory pointer, + 4 next entry; the address is used as a number, the start and end of the walk); entry + 0 (ptr territory), + 4 (ptr next entry); territory+0x154+32 x square:ptr building on each of the 36 squares (0 for none); building + 0x4 (i8 type), + 0xe (i8 owning minister number, 4 Technology), + 0x19 + bar (i8 bar share %); 0x4979b0:i8 building table + 0xc energy upkeep, low byte (0x4979a4 + 40 x type); 0x4979d8:i8 building table + 0x34, the energy upkeep (+ 0xc) of the next type (0x4979a4 + 40 x (type + 1)), low byte; 0x4b58ec:ptr the Technology minister's slot in the player record (set by 0x419eb9); slot + 0x3e (i16 power share); 0x4b5768:i16 all ministers' Electronics requests (Commerce demand array 0x4b5758, 16-bit value 8); 0x4b4d28:i32 the colony's Electronics stock (colony stats 0x4b4ce8 + 0x40); [ebp-0x38]:u32 the caller's saved ebx, read only when a Technology building has no research bar |
| Writes | none (only its own stack: a 4-entry array of 32-bit bar shares at [ebp-0x34], cleared by 0x45f34c; and, when a Technology building has neither a construction nor a research bar and is not already upgrading, 100 into the caller's saved ebx at [ebp-0x38]) |
| Random | none |
| Calls | 0x412e57 ComputerPlayerBuildingBarIndexOfKind; 0x45f34c; 0x430287 DebugLogMessageWrite; 0x445cb7 SendBuildingBarShares |
| Called by | 0x419eb9 TechnologyMinisterOrders |
| Data | buildings.csv |
| Tests |  |

## What it does

Sets the bar shares of every building the Technology minister owns in the colony's territories and sends them (command 25, SendBuildingBarShares): construction 100% when it has a construction bar; else, when it has an upgrade bar, upgrade kept at 100% if it already is (and no research share), otherwise upgrade 0% and then research 100%, or electronics 100% when it has an electronics bar and all ministers' Electronics requests exceed the colony's Electronics stock. Last, one building chosen during the walk (the last one already upgrading at 100%, else the first with an upgrade bar, if its upkeep rise did not refuse it) is sent again with upgrade 100% and every other bar 0%; a building whose upgrade would raise energy upkeep beyond the minister's power share gets upgrade 0% and is never chosen.

## How it is used

Called once per turn by the Technology minister's orders 0x419eb9 (F33.14), after 0x419eb9 has stored the minister's slot at 0x4b58ec and before the staffing 0x4170ea. Every building the Technology minister can own (families 5 and 11 by 0x413b08, types 17 to 19 by its own placement, University by the script steps) has a research bar among bars 1 to 4, so the research_bar -1 path (the reads and the write of the saved ebx at [ebp - 0x38], which would hand 0x4170ea slot 100) is not reached in play.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x34; push ebx; push esi; push edi ; 0x419b33-0x419b3b
# argument 1 (player number) is never read
# u32 bar_shares[4] lies at [ebp - 0x34]; the caller's saved ebx lies just below it at [ebp - 0x38]
ptr entry = 0x4b4d60     # first entry of the colony's territory list ring (10-byte entries: + 0 territory, + 4 next entry) ; 0x419b3c
ptr candidate = 0     # the building to upgrade at the end ; 0x419b43-0x419b45
ptr candidate_territory = 0                                      ; 0x419b48-0x419b4a
i32 upgrade_bar_count = 0     # Technology buildings seen with an upgrade bar and no construction bar ; 0x419b4d-0x419b4f
while entry != 0x4b4d60     # tested at the end of each pass; the first pass always runs ; 0x419cba-0x419cc2
    ptr territory = u32[entry + 0]                               ; 0x419b52-0x419b57
    i32 square = 0                                               ; 0x419b5a
    while square < 36 (signed)     # tested at the end of each pass; the first pass always runs ; 0x419ca8-0x419cab
        ptr building = u32[territory + 0x154 + square * 32]     # building on the square, 0 for none (shift by 5 wraps) ; 0x419b5c-0x419b64
        if building != 0 and sx8(i8[building + 0xe]) == 4     # owned by the Technology minister (minister number 4) ; 0x419b6b-0x419b7a
            i32 bars_done = 0     # 1: no research or electronics share is set ; 0x419b80-0x419b82
            i32 construction_bar = ComputerPlayerBuildingBarIndexOfKind 0x412e57(building, 2)     # bar code 2 construction; -1 for none ; 0x419b85-0x419b8d
            i32 upgrade_bar = ComputerPlayerBuildingBarIndexOfKind 0x412e57(building, 0x11)     # bar code 17 upgrade; -1 for none ; 0x419b90-0x419b98
            i32 research_bar = ComputerPlayerBuildingBarIndexOfKind 0x412e57(building, 5)     # bar code 5 research; -1 for none ; 0x419b9a-0x419ba2
            i32 electronics_bar = ComputerPlayerBuildingBarIndexOfKind 0x412e57(building, 6)     # bar code 6 electronic parts; -1 for none; kept at [ebp - 0x24], where bar_shares[4] would land ; 0x419ba5-0x419bad
            call 0x45f34c(address of bar_shares, 0, 16)     # C runtime memset: bar_shares cleared; cdecl ; 0x419bb0-0x419bbd
            if construction_bar != -1                            ; 0x419bc0-0x419bc4
                u32[ebp - 0x34 + construction_bar * 4] = 100     # bar_shares[construction_bar] ; 0x419bc6-0x419bc9
                bars_done = 1                                    ; 0x419bd1-0x419bd8
            else
                if upgrade_bar != -1                             ; 0x419bda-0x419bdd
                    i32 upkeep_rise = sx8(i8[0x4979d8 + sx8(i8[building + 4]) * 40]) - sx8(i8[0x4979b0 + sx8(i8[building + 4]) * 40])     # energy upkeep of the next type minus that of this type (building table + 0x34 and + 0xc, low bytes) ; 0x419bdf-0x419bfd
                    if upkeep_rise > sx16(i16[u32[0x4b58ec] + 0x3e]) (signed)     # above the Technology minister's power share (slot + 0x3e) ; 0x419bff-0x419c0b
                        u32[ebp - 0x34 + upgrade_bar * 4] = 0     # bar_shares[upgrade_bar] ; 0x419c48-0x419c4a
                    else
                        if sx8(i8[building + 0x19 + upgrade_bar]) == 100     # the building is already upgrading at 100% ; 0x419c0d-0x419c15
                            u32[ebp - 0x34 + upgrade_bar * 4] = 100     # bar_shares[upgrade_bar]: kept at 100% ; 0x419c17
                            candidate = building                 ; 0x419c1f
                            candidate_territory = territory      ; 0x419c22-0x419c25
                            bars_done = 1                        ; 0x419c28-0x419c2f
                        else
                            if upgrade_bar_count == 0, candidate = building     # the first building with an upgrade bar ; 0x419c31-0x419c37
                            candidate_territory = territory     # set even when candidate was not changed ; 0x419c3a-0x419c3d
                            u32[ebp - 0x34 + upgrade_bar * 4] = 0     # bar_shares[upgrade_bar] ; 0x419c40-0x419c46
                        end
                    end
                    upgrade_bar_count = upgrade_bar_count + 1     # counted also when the upkeep rise refused the upgrade ; 0x419c4e
                end
            end
            if bars_done == 0                                    ; 0x419c51-0x419c55
                # the test reads the share at the research index, not the index: with research_bar -1 it reads the caller's saved ebx at [ebp - 0x38]
                if u32[ebp - 0x34 + research_bar * 4] != -1      ; 0x419c57-0x419c5f
                    if electronics_bar != -1 and sx16(i16[0x4b5768]) > i32[0x4b4d28] (signed)     # all ministers' Electronics requests above the colony's Electronics stock ; 0x419c61-0x419c74
                        u32[ebp - 0x34 + electronics_bar * 4] = 100     # bar_shares[electronics_bar] ; 0x419c76-0x419c81
                    else
                        u32[ebp - 0x34 + research_bar * 4] = 100     # bar_shares[research_bar]; with research_bar -1 this writes the caller's saved ebx ; 0x419c83-0x419c8e
                    end
                else
                    DebugLogMessageWrite 0x430287(0x476a70)     # appends "Turn N: Tech minister has building with no research capability???" to DEBUG.TXT (through 0x430140) ; 0x419c90-0x419c95
                end
            end
            SendBuildingBarShares 0x445cb7(territory, building, address of bar_shares)     # command 25 ; 0x419c9a-0x419ca2
        end
        square = square + 1                                      ; 0x419ca7
    end
    entry = u32[entry + 4]     # next entry                      ; 0x419cb1-0x419cb7
end
if candidate != 0                                                ; 0x419cc8-0x419ccc
    call 0x45f34c(address of bar_shares, 0, 16)     # C runtime memset: bar_shares cleared; cdecl ; 0x419cce-0x419cdb
    i32 candidate_upgrade_bar = ComputerPlayerBuildingBarIndexOfKind 0x412e57(candidate, 0x11)     # bar code 17 upgrade ; 0x419cde-0x419ce3
    u32[ebp - 0x34 + candidate_upgrade_bar * 4] = 100     # bar_shares[candidate_upgrade_bar]: upgrade 100%, every other bar 0% ; 0x419ce8
    SendBuildingBarShares 0x445cb7(candidate_territory, candidate, address of bar_shares)     # command 25, a second one for this building ; 0x419cf0-0x419cfa
end
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4     # eax is left as the last callee left it; the caller does not read it ; 0x419cff-0x419d05
```
