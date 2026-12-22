# 0x41476c ComputerPlayerTerritoryNeedingCultureFind
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41476c |
| Name | ComputerPlayerTerritoryNeedingCultureFind |
| Range | 0x41476c-0x4147e7 123 sha256:9af63ca370ff8c1318d1b506b7d3a9b630da950a7f2f0bb6c678f636601c434b |
| System | 12 |
| File | 12_computer_players/0x41476c_ComputerPlayerTerritoryNeedingCultureFind.md |
| Status | written |
| Build order | 0 |
| Tracker | 511 |
| Rules | F33.16 |
| Arguments | stdcall ret 8; player:i32@[ebp+8] (player number); list:ptr@[ebp+0xc] (first node of the circular territory list, node + 0 territory, node + 4 next; every caller passes 0x4b4d60) |
| Returns | ptr@eax the first listed territory record with morale under 100 and no finished culture building, or 0 (also 0 when the player's race has riot threshold 0) |
| Reads | 0x4ed50e:i8 player records + 2 race (0x25e-byte records from 0x4ed50c); 0x4b8726:u16 race table row 21 riot threshold (working table 0x4b8600 + 14 x 21, 16-bit value per race); list node + 0 (ptr territory), + 4 (ptr next node); territory + 0x27 (i8 morale), + 0x154 + 32 x square (ptr building of each of the 36 squares); building + 0x5 (i8 family), + 0x14 (u16 labor left) |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x41483c ComputerPlayerBuildUpOneStepScriptChoose; 0x4161b2 ComputerPlayerBuildUpConstructionSitesOfTypeStaff; 0x4163b4 ComputerPlayerBuildUpScriptRun |
| Data | races.csv; buildings.csv |
| Tests | T3-0x41476c-01 |

## What it does

Returns 0 when the player's race has riot threshold 0 (race table row 21); otherwise walks the circular territory list from its first node and returns the first territory whose morale (+0x27, signed) is under 100 and none of whose 36 squares holds a finished (labor left 0) culture building (family 6); 0 when there is none.

## How it is used

Bob's one-step script 0x41483c uses it to pick a Museum for Labor; 0x4161b2 and 0x4163b4 use it for Museum steps (F33.16).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx; push esi; push edi   ; 0x41476c-0x414771
ptr node = argument 2     # first node of the circular territory list: node + 0 territory, node + 4 next ; 0x414772
ptr first = node                                             ; 0x414775
i32 race = sx8(i8[0x4ed50e + argument 1 * 0x25e])     # player records + 2 race (signed product, lower 32 bits kept) ; 0x414778-0x41477f
if u16[0x4b8726 + race * 2] == 0, return 0     # race table row 21 riot threshold 0: the race never riots ; 0x414787-0x414790
while node != first     # tested at the end of each pass; the first pass always runs ; 0x4147d9-0x4147dc
{
    ptr territory = u32[node]                                ; 0x414792
    if sx8(i8[territory + 0x27]) < 100 (signed)     # morale ; 0x414794-0x41479b
    {
        i32 found = 0                                        ; 0x41479d
        i32 square = 0                                       ; 0x41479f
        while square < 36 (signed)     # tested at the end of each pass; the first pass always runs ; 0x4147c9-0x4147cc
        {
            ptr building = u32[territory + 0x154 + square * 32]     # building on the square ; 0x4147a1-0x4147a6
            if building != 0 and u16[building + 0x14] == 0 and sx8(i8[building + 0x5]) == 6     # finished (labor left 0) culture building (family 6) ; 0x4147ad-0x4147bf
            {
                found = 1                                    ; 0x4147c1
                break     # out of the square loop            ; 0x4147c6
            }
            square = square + 1                              ; 0x4147c8
        }
        if found == 0, return territory                      ; 0x4147ce-0x4147d4
    }
    node = u32[node + 0x4]     # next                        ; 0x4147d6
}
return 0                                                     ; 0x4147de
frame pop edi; pop esi; pop ecx; pop ebp; ret 8              ; 0x4147e0-0x4147e4
```
