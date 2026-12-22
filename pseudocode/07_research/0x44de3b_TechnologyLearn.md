# 0x44de3b TechnologyLearn
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44de3b |
| Name | TechnologyLearn |
| Range | 0x44de3b-0x44df27 236 sha256:f155b1289fbaeaabad7c9557588d089b58c40d5865cb967404f4f85a30925dcd |
| System | 7 |
| File | 07_research/0x44de3b_TechnologyLearn.md |
| Status | written |
| Build order | 1 |
| Tracker | 1717 |
| Rules | Formulas 24 |
| Arguments | stdcall ret 8; player:i32@[ebp+8] (player number 0 to 6); technology:ptr@[ebp+0xc] (technology record, 0x498be4 + 40 x technology number) |
| Returns | none |
| Reads | 0x498be4-0x499184:u16 technology table (40-byte records 0 to 35): + 0 known-by-player bits, + 0x1c level, + 0x20 leads-to technology numbers (4 16-bit values); technology + 0 known-by-player bits, + 0x20 leads-to; 0x479338:u32 version limits getter (pointer to 0x42fdf4 full or 0x42fd99 limited, called with key 3: visible level cap); 0x49915c:i16 Time Dilation known-by-player bits (technology 35) |
| Writes | technology + 0 known-by-player bits (the player's bit set), + 2 visible-to-player bits (the player's bit cleared); 0x498be4-0x499184:u16 technology table + 2 visible-to-player bits of the leads-to technologies (and for a two-level race their leads-to technologies); 0x49915e:u16 Time Dilation visible-to-player bits |
| Random | none |
| Calls | indirect@0x44de8b; 0x44dd0e PlayersWithTwoLevelTechnologyView; indirect@0x44decd |
| Called by | 0x4275ed SkirineenTechnologyPurchaseApply; 0x4401ae RiotsAndDefectionsInTerritory; 0x4414c8 HomeSettlementSetup; 0x441aea ArtifactFind; 0x444853 ResearchCompleteCheat; 0x44df27 ResearchProgressOfPlayerAdvance; 0x451365 MissionPassResultsApply |
| Data | technologies.csv; setup.json#tables.version_limits |
| Tests | T3-0x44de3b-01 |

## What it does

Marks the technology known by the player and no longer visible (open) to that player; then each of its four leads-to technologies that the player does not know becomes visible to the player when its level is below the version limit for key 3 (0x479338(3): 10 in the full version, 3 in the limited one), and when the player's race has the two-level view (0x44dd0e, Maug) the same is done for the four leads-to technologies of each of those four. Last, when the player does not know Time Dilation but knows all of technologies 1 to 34, Time Dilation becomes visible to the player (with no level cap test).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8; push ebx; push esi; push edi ; 0x44de3b-0x44de43
i32 player = argument 1     # player number 0 to 6           ; 0x44de44
u32 bit = 1 << player     # shift count is player & 31        ; 0x44de47-0x44de4c
ptr learned = argument 2     # technology record 0x498be4 + 40 x technology ; 0x44de4e
u16[learned + 0] = u16[learned + 0] | trunc16(bit)     # known-by-player bits: the player knows it ; 0x44de51
u16[learned + 0x2] = u16[learned + 0x2] & trunc16(bitwise not bit)     # visible-to-player bits: no longer open to research ; 0x44de54-0x44de5c
i32 slot = 0     # local_0x4                                    ; 0x44de60-0x44de62
while slot < 4 (signed)     # tested at the end of each pass; the first pass always runs ; 0x44dee5-0x44deec
    ptr child = 0x498be4 + sx16(i16[argument 2 + 0x20 + slot * 2]) * 40     # leads-to technology number (0 = empty slot, gives record 0 Nothing); local_0x8 ; 0x44de65-0x44de7c
    if (sx16(i16[child + 0]) & bit) == 0     # the player does not know it yet ; 0x44de7f-0x44de87
        i32 level_limit = call u32[0x479338](3)     # version limits getter, stdcall ret 4: 0x42fdf4 full version gives 10 for key 3, 0x42fd99 limited version gives 3 ; 0x44de89-0x44de8b
        if level_limit > sx16(i16[child + 0x1c]) (signed)     # level below the cap ; 0x44de91-0x44de9a
            u16[child + 0x2] = u16[child + 0x2] | trunc16(bit)     # visible to the player ; 0x44de9c-0x44de9f
        end
    end
    if (PlayersWithTwoLevelTechnologyView 0x44dd0e() & bit) != 0     # the player's race has race table row 49 set (Maug) ; 0x44dea3-0x44deaa
        i32 grandslot = 0                                        ; 0x44deac
        while grandslot < 4 (signed)     # tested at the end of each pass; the first pass always runs ; 0x44dedf-0x44dee3
            ptr grandchild = 0x498be4 + sx16(i16[child + 0x20 + grandslot * 2]) * 40     # the child's leads-to technology ; 0x44deae-0x44debe
            if (sx16(i16[grandchild + 0]) & bit) == 0     # the player does not know it yet ; 0x44dec4-0x44dec9
                level_limit = call u32[0x479338](3)     # version limits getter 0x42fdf4 or 0x42fd99, as above ; 0x44decb-0x44decd
                if level_limit > sx16(i16[grandchild + 0x1c]) (signed) ; 0x44ded3-0x44ded9
                    u16[grandchild + 0x2] = u16[grandchild + 0x2] | trunc16(bit)     # visible to the player ; 0x44dedb
                end
            end
            grandslot = grandslot + 1                            ; 0x44dedf
        end
    end
    slot = slot + 1                                              ; 0x44dee5
end
if (sx16(i16[0x49915c]) & bit) == 0     # Time Dilation (technology 35) known-by bits: not known yet ; 0x44def2-0x44defb
    i32 technology = 1                                           ; 0x44defd
    while technology < 0x23 (signed)     # tested at the end of each pass; the first pass always runs ; 0x44df12-0x44df15
        if (sx16(i16[0x498be4 + technology * 40]) & bit) == 0, go to done     # one of technologies 1 to 34 not known: Time Dilation stays hidden ; 0x44df02-0x44df0f
        technology = technology + 1                              ; 0x44df11
    end
    u16[0x49915e] = u16[0x49915e] | trunc16(bit)     # Time Dilation visible-to bits: visible to the player ; 0x44df17
end
done: frame pop edi; pop esi; pop ebx; pop ecx; pop ecx; pop ebp; ret 8 ; 0x44df1e-0x44df24
```
