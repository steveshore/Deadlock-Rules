# 0x44dfdc TechnologyTableReset
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44dfdc |
| Name | TechnologyTableReset |
| Range | 0x44dfdc-0x44e035 89 sha256:74973ed530b3e23f1c5556b49a878c9e3b5ffe365c1124fab0027c51ae3d30f3 |
| System | 7 |
| File | 07_research/0x44dfdc_TechnologyTableReset.md |
| Status | written |
| Build order | 1 |
| Tracker | 1720;179 |
| Rules | F24.1; F23.2 |
| Arguments | cdecl, no arguments read |
| Returns | none |
| Reads | 0x498be4-0x499184:u16 technology table (40-byte records 0 to 35) + 0x1c level |
| Writes | 0x498be4-0x499184 technology table (40-byte records 0 to 35): + 0 known-by-player bits (0), + 2 visible-to-player bits, + 6 to + 0x13 progress 16-bit values of players 0 to 6 (0) |
| Random | none |
| Calls | 0x44dd0e PlayersWithTwoLevelTechnologyView; 0x45f34c |
| Called by | 0x44195c GameVariablesReset; 0x442dd1 MainRoutineAndTurnLoop |
| Data | technologies.csv |
| Tests | T3-0x44dfdc-01 |

## What it does

Resets the 36 technology records for a new game (F24.1): nobody knows any technology and all progress is 0; a level-1 technology becomes visible to all players 0 to 6 (0x7f), a level-2 technology only to the players of a two-level race (0x44dd0e, Maug), and every other record (technology 0 and levels 3 to 8) is hidden.

## How it is used

Called by ResetVariables 0x44195c (program start and the start of a load, before any race is set) and by the main routine at 0x44311b after the working race table is built, skipped for a loaded game (F23.2).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi      ; 0x44dfdc-0x44dfe1
ptr technology = 0x498be4     # technology table record 0 (40-byte records, 36 of them) ; 0x44dfe2
u32 two_level_players = PlayersWithTwoLevelTechnologyView 0x44dd0e()     # bit p set when player p's race has race table row 49 set ; 0x44dfe7-0x44dfec
i32 index = 0                                                    ; 0x44dfee
while index < 0x24 (signed)     # tested at the end of each pass; the first pass always runs ; 0x44e02b-0x44e02e
    if u16[technology + 0x1c] == 1     # level 1 ; 0x44dff0-0x44dff5
        u16[technology + 0x2] = 0x7f     # visible to every player 0 to 6 ; 0x44dff7-0x44dffd
    else
        if u16[technology + 0x1c] == 2     # level 2 ; 0x44dfff-0x44e004
            u16[technology + 0x2] = trunc16(two_level_players)     # visible only to players of a two-level race (Maug) ; 0x44e006-0x44e00a
        else
            u16[technology + 0x2] = 0     # every other level (technology 0 has level 0) starts hidden ; 0x44e00c
        end
    end
    u16[technology + 0] = 0     # no player knows it ; 0x44e012
    call 0x45f34c(technology + 0x6, 0, 0xe)     # C runtime fill of 14 bytes with 0 (memset): progress values of players 0 to 6; cdecl ; 0x44e017-0x44e024
    index = index + 1                                            ; 0x44e027
    technology = technology + 0x28                               ; 0x44e028
end
frame pop edi; pop esi; pop ebx; pop ebp; ret                    ; 0x44e030-0x44e034
```
