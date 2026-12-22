# 0x41f3e0 TerritoryBuildingSitesCount
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41f3e0 |
| Name | TerritoryBuildingSitesCount |
| Range | 0x41f3e0-0x41f40a 42 sha256:6293303093615f9ea20433ed2f55fde1569df412a6ae428ce570b18da60a8093 |
| System | 1 |
| File | 01_setup_world/0x41f3e0_TerritoryBuildingSitesCount.md |
| Status | written |
| Build order | 0 |
| Tracker | 701 |
| Rules | F29.1 + F27.6 |
| Arguments | stdcall ret 4; territory:ptr@[ebp+8] (territory record) |
| Returns | i32@eax the number of the territory's 36 grid squares whose type 16-bit value is not 0xfff, 0 to 36 |
| Reads | territory + 0x142 + 32 x square:u16 square type value (squares 0 to 35; 0xfff = no building site) |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x451365 MissionPassResultsApply; 0x45cb34 LandingBestScoringTerritory; 0x45cda6 LandingTerritoryHoverText |
| Data | none |
| Tests | T3-0x41f3e0-01 |

## What it does

Counts the squares of the territory's 6 x 6 grid that are building sites: those whose whole type 16-bit value (square record + 2) is not 0xfff. Squares that already hold a building count too.

## How it is used

A term of the computer landing score (F29.1 .228350; 0x45cb34) and shown on the landing screen (0x45cda6); Build Settlement (0x451bd9 in 0x451365) ends at once when it is 0.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                           ; 0x41f3e0-0x41f3e3
ptr territory = argument 1                                       ; 0x41f3e4
i32 sites = 0                                                    ; 0x41f3e7
i32 square = 0                                                   ; 0x41f3e9
while square < 36 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41f3fe-0x41f401
    if u16[territory + 0x142 + square * 32] != 0xfff, sites = sites + 1     # square type 16-bit value (whole 16-bit value, flag bits included); 0xfff = no building site ; 0x41f3eb-0x41f3fc
    square = square + 1                                          ; 0x41f3fd
end
return sites                                                     ; 0x41f403
frame pop ebx; pop ebp; ret 4                                    ; 0x41f405-0x41f407
```
