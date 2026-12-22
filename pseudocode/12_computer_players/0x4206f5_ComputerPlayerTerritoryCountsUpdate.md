# 0x4206f5 ComputerPlayerTerritoryCountsUpdate
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4206f5 |
| Name | ComputerPlayerTerritoryCountsUpdate |
| Range | 0x4206f5-0x420755 96 sha256:76f6c2ebb1b45305a15b1412b170844ddbbef6b3a0e1195948cc9cc0619f3fb3 |
| System | 12 |
| File | 12_computer_players/0x4206f5_ComputerPlayerTerritoryCountsUpdate.md |
| Status | written |
| Build order | 17 |
| Tracker | 722 |
| Rules | F33.15 (.344005) |
| Arguments | stdcall ret 4; viewer:i32@[ebp+8] (the computer player whose view is built, 0 to 6) |
| Returns | none |
| Reads | none |
| Writes | 0x4b4ce8:u8 colony summary record of 0x78 bytes (the address is passed to 0x43f4b5, which fills it for the viewer) |
| Random | none |
| Calls | 0x43f4b5 ColonySummaryBuild; 0x41fe57 ComputerPlayerContinentCountsReset; 0x41f6e7 ComputerPlayerLandGroupsNumber; 0x41f9a0 ComputerPlayerRegionRecordsCount; 0x41ffd9 ComputerPlayerSeenUnitStrengthsCount; 0x420190 ComputerPlayerSeenBuildingsCount; 0x420462 ComputerPlayerContinentTerritoriesByOwnerCount; 0x420567 ComputerPlayerSeenColonistStrengthsCount; 0x4204d7 ComputerPlayerContinentLevelsOfAllPlayersSet; 0x4204ff ComputerPlayerContinentHighestPlayerStrengthsSet; 0x4205fb ComputerPlayerTerritoryWorthSet |
| Called by | 0x421053; 0x4362ca AllPlayersOrdersGive |
| Data | none |
| Tests |  |

## What it does

Builds the computer player's view counts for this turn, in this order: the colony summary 0x43f4b5 into 0x4b4ce8, the continent counts reset, the land groups, the regions 0x41f9a0, the seen unit strengths, the seen buildings, the continent territories by owner, the seen colonist strengths, the continent levels of all players, the highest player strengths over every player but the viewer (mask (not (1 << viewer)) & 0x7f), and the territory worth.

## How it is used

Called on the host by the orders step 0x4362ca for each colony of type 3 or more, after its territory list 0x412200 and before its personality change 0x414f00 and turn routine; 0x421053, which nothing calls, is a debug caller. Draws no random number, and none of its callees does (0x42a312 under 0x43f3b8 draws only when its second argument is not 0, and 0x43f3b8 passes 0).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                              ; 0x4206f5-0x4206f8
i32 viewer = i32[ebp + 8]     # the computer player whose view is built, 0 to 6 ; 0x4206f9
ColonySummaryBuild 0x43f4b5(0x4b4ce8, viewer)     # colony summary of the viewer into the 0x78-byte record 0x4b4ce8 ; 0x4206fc-0x420702
ComputerPlayerContinentCountsReset 0x41fe57()                        ; 0x420707
ComputerPlayerLandGroupsNumber 0x41f6e7(viewer)                      ; 0x42070c-0x42070d
ComputerPlayerRegionRecordsCount 0x41f9a0(viewer)     # region records                           ; 0x420712-0x420713
ComputerPlayerSeenUnitStrengthsCount 0x41ffd9(viewer)                ; 0x420718-0x420719
ComputerPlayerSeenBuildingsCount 0x420190(viewer)                    ; 0x42071e-0x42071f
ComputerPlayerContinentTerritoriesByOwnerCount 0x420462(viewer)      ; 0x420724-0x420725
ComputerPlayerSeenColonistStrengthsCount 0x420567(viewer)            ; 0x42072a-0x42072b
ComputerPlayerContinentLevelsOfAllPlayersSet 0x4204d7(viewer)        ; 0x420730-0x420731
u32 other_players = (bitwise not (1 << (viewer & 31))) & 0x7f     # every player 0 to 6 but the viewer ; 0x420736-0x420741
ComputerPlayerContinentHighestPlayerStrengthsSet 0x4204ff(other_players) ; 0x420744-0x420745
ComputerPlayerTerritoryWorthSet 0x4205fb(viewer)                     ; 0x42074a-0x42074b
frame pop ebx; pop ebp; ret 4                                       ; 0x420750-0x420752
```
