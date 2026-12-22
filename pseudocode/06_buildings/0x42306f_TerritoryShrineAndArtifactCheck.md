# 0x42306f TerritoryShrineAndArtifactCheck
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42306f |
| Name | TerritoryShrineAndArtifactCheck |
| Range | 0x42306f-0x4230a7 56 sha256:1dbb33ab88e389fb015e2d9b5c7e296be45458bdecbe0dcbab905c7366e3f337 |
| System | 6 |
| File | 06_buildings/0x42306f_TerritoryShrineAndArtifactCheck.md |
| Status | written |
| Build order | 9 |
| Tracker | 780 |
| Rules | F10.1; F23.4 |
| Arguments | stdcall ret 4; territory:ptr@[ebp+8] (territory record just landed on, settled or captured) |
| Returns | none |
| Reads | territory + 0x1c (u8 flags, bit 0x10 ancient artifact), + 0x20 (i8 owner) |
| Writes | none |
| Random | none |
| Calls | 0x428d62 BuildingOfFamilyFind; 0x437021 EventMessagePost; 0x441aea ArtifactFind |
| Called by | 0x4232da TerritoryCleanUpAfterBattle; 0x441680 NewGamePlayersAndWorldSetup; 0x451365 MissionPassResultsApply |
| Data | buildings.csv |
| Tests | T3-0x42306f-01 |

## What it does

When the territory holds a Native Shrine (a building of family 11, finished or not, found by BuildingOfFamilyFind 0x428d62 from square 0), posts message 59 "Our colonists in %s have unearthed a native shrine!" to the territory's owner (0x437021). Then, when the territory has the ancient-artifact flag (+ 0x1c bit 0x10), runs the artifact find 0x441aea.

## How it is used

Called on landing (0x441911), on settling by a Colonizer (0x451c13, spec W1) and on capture (0x4233e6 in the after-battle clean-up, F23.4). Draw order: the routine draws nothing itself; the artifact find 0x441aea, run only for an artifact territory, draws RandomBelowLimit(6) at 0x441b0e. The messages draw nothing: 59 (posted here) and 60 (posted by 0x441aea) have no case in the reaction routines 0x4153dd and 0x415138 and draw nothing.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                       ; 0x42306f-0x423072
ptr territory = argument 1                                   ; 0x423073
if BuildingOfFamilyFind 0x428d62(territory, 11, 0) != -1     # a Native Shrine (family 11), finished or not, on any square ; 0x423076-0x423081
    EventMessagePost 0x437021(sx8(i8[territory + 0x20]), 59, territory, 0, 0, 0)     # post message 59 "unearthed a native shrine" to the owner ; 0x423083-0x423091
end
if (u8[territory + 0x1c] & 0x10) != 0     # the territory holds an ancient artifact ; 0x423096-0x42309a
    call 0x441aea(territory)     # artifact find                 ; 0x42309c-0x42309d
end
frame pop ebx; pop ebp; ret 4                                ; 0x4230a2-0x4230a4
```
