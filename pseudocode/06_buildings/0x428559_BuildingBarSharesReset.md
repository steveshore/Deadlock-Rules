# 0x428559 BuildingBarSharesReset
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x428559 |
| Name | BuildingBarSharesReset |
| Range | 0x428559-0x4285cf 118 sha256:62ef8fe2f3234d2f7244913741b1c037e1baf6e28b11d8fd9962f6c3d9123c69 |
| System | 6 |
| File | 06_buildings/0x428559_BuildingBarSharesReset.md |
| Status | written |
| Build order | 0 |
| Tracker | 905 |
| Rules | F28.4 + G12 |
| Arguments | stdcall ret 4; building:ptr@[ebp+8] (building record, may be 0) |
| Returns | none |
| Reads | building+0x14:u16 labor left; building+0x1e:u8 bar codes of bars 0 to 3 (4 bytes, 0 = no bar); building+0x19:u8 the share of the last bar in use (added to) |
| Writes | building+0x19:u8 bar shares % of bars 0 to 4 (5 bytes; bar 4 only when labor is left) |
| Random | none |
| Calls | none |
| Called by | 0x4290eb NewBuildingRecordFill; 0x42a312 TerritoryProductionBarsApply |
| Data | none |
| Tests | T3-0x428559-01 |

## What it does

Resets a building's bar shares: with labor left (a site or a damaged building, F28.4) bar 0, the construction bar, gets 100 and bars 1 to 4 get 0. Otherwise each of bars 0 to 3 whose code is not 0 gets 100 / n (n = how many, signed division rounding toward zero), and the last of them also gets the remainder added (for example 33, 33, 34); bar 4 and bars whose code is 0 keep their shares, and with no bar in use bar 0's share has 100 added to it.

## How it is used

Called when a building is placed (0x4290eb, G12) and, for a human colony only, when a site or a damaged building is finished in the territory production 0x42a312 (0x42a690); a computer colony there gets 100 on bar 1 when bar 1 has a code, else on bar 0, instead.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi      ; 0x428559-0x42855e
ptr building = argument 1                                        ; 0x42855f
if building == 0, return     # jumps to the frame exit           ; 0x428562-0x428564
if u16[building + 0x14] != 0     # labor left: a site or a damaged building ; 0x428566-0x42856b
    i32 bar = 1                                                  ; 0x42856d
    while bar < 5 (signed)     # tested after the body; bar starts at 1 ; 0x428578-0x42857b
        u8[building + 0x19 + bar] = 0     # shares of bars 1 to 4 become 0 ; 0x428572
        bar = bar + 1                                            ; 0x428577
    end
    u8[building + 0x19] = 100     # bar 0, the construction bar, gets everything ; 0x42857d
    return     # jumps to the frame exit                         ; 0x428581
end
i32 bars_in_use = 0                                              ; 0x428583
i32 total = 0                                                    ; 0x428585
i32 last_bar = 0                                                 ; 0x428587
i32 bar = 0                                                      ; 0x428589
while bar < 4 (signed)     # bars 0 to 3 only; tested after the body ; 0x428596-0x428599
    if u8[building + 0x1e + bar] != 0     # the bar's code: the bar makes something ; 0x42858b-0x428590
        bars_in_use = bars_in_use + 1                            ; 0x428592
        last_bar = bar                                           ; 0x428593
    end
    bar = bar + 1                                                ; 0x428595
end
if bars_in_use != 0                                              ; 0x42859b-0x42859d
    i32 share = 100 / bars_in_use     # signed, rounds toward zero; the remainder is dropped ; 0x42859f-0x4285a7
    bar = 0                                                      ; 0x4285a9
    while bar < 4 (signed)     # tested after the body           ; 0x4285b9-0x4285bc
        if u8[building + 0x1e + bar] != 0                        ; 0x4285ab-0x4285b0
            u8[building + 0x19 + bar] = trunc8(share)            ; 0x4285b2
            total = total + share                                ; 0x4285b6
        end
        bar = bar + 1                                            ; 0x4285b8
    end
end
# the last bar in use gets what the equal shares leave of 100 added to its share. With no bar in use, bar 0's share gets 100 added
u8[building + 0x19 + last_bar] = trunc8(u8[building + 0x19 + last_bar] + trunc8(100 - trunc8(total))) ; 0x4285be-0x4285c4
frame pop edi; pop esi; pop ebx; pop ebp; ret 4                  ; 0x4285c8-0x4285cc
```
