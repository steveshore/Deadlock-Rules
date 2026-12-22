# 0x4204d7 ComputerPlayerContinentLevelsOfAllPlayersSet
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4204d7 |
| Name | ComputerPlayerContinentLevelsOfAllPlayersSet |
| Range | 0x4204d7-0x4204ff 40 sha256:3163a1b88c4830c8d515a5cd72a5b631efcd320707d9c700bbb35658605ca65c |
| System | 12 |
| File | 12_computer_players/0x4204d7_ComputerPlayerContinentLevelsOfAllPlayersSet.md |
| Status | written |
| Build order | 1 |
| Tracker | 718 |
| Rules | F33.15 + .333535 |
| Arguments | stdcall ret 4; viewer:i32@[ebp+8] (the computer player whose view is built, 0 to 6) |
| Returns | none |
| Reads | none |
| Writes | none (ComputerPlayerContinentLevelOfPlayerSet 0x420332 writes the levels, continent record + 0x18 + 4 x player) |
| Random | none |
| Calls | 0x420332 ComputerPlayerContinentLevelOfPlayerSet |
| Called by | 0x4206f5 ComputerPlayerTerritoryCountsUpdate |
| Data | none |
| Tests |  |

## What it does

Sets every player's level on every continent in the viewer's view: for each player 0 to 6 (outer loop) and each continent 0 to 31 (inner loop) it calls ComputerPlayerContinentLevelOfPlayerSet 0x420332(continent, player, viewer).

## How it is used

The continent levels step of the territory counts 0x4206f5 before each computer player's turn, after the continent territory counts 0x420462 and the colonist strength 0x420567 (spec .344005, .333535).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x4204d7-0x4204dc
i32 viewer = argument 1     # the computer player whose view is built ; 0x4204dd
i32 player = 0                                                   ; 0x4204e0
while player < 7 (signed)     # tested at the end of each pass; the first pass always runs ; 0x4204f3-0x4204f6
    i32 continent = 0                                            ; 0x4204e2
    while continent < 32 (signed)     # tested at the end of each pass; the first pass always runs ; 0x4204ed-0x4204f0
        ComputerPlayerContinentLevelOfPlayerSet 0x420332(continent, player, viewer) ; 0x4204e4-0x4204e7
        continent = continent + 1                                ; 0x4204ec
    end
    player = player + 1                                          ; 0x4204f2
end
frame pop edi; pop esi; pop ebx; pop ebp; ret 4                  ; 0x4204f8-0x4204fc
```
