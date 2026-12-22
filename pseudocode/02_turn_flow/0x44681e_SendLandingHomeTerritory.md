# 0x44681e SendLandingHomeTerritory
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44681e |
| Name | SendLandingHomeTerritory |
| Range | 0x44681e-0x446843 37 sha256:82c8e279ba8454151ed077aa56fd3145f098083af72e6af6bd2d785fe9de7240 |
| System | 2 |
| File | 02_turn_flow/0x44681e_SendLandingHomeTerritory.md |
| Status | written |
| Build order | 23 |
| Tracker | 1555 |
| Rules | T4 |
| Arguments | stdcall ret 8; player_number:i32@[ebp+8] (the local player 0x4dd920); territory_number:i32@[ebp+0xc] (the chosen landing territory, from 0x4af4d4) |
| Returns | none |
| Reads | none |
| Writes | the network command through 0x446945; the player's home territory and the territory's owner through LandingHomeTerritoryApply 0x45ccc4 |
| Random | none |
| Calls | 0x446945 SendCommand; 0x45ccc4 LandingHomeTerritoryApply |
| Called by | 0x45ca25 LandingDialogCommand |
| Data | none |
| Tests |  |

## What it does

Sends command 46 (home landing territory: player number, territory number) to the other machines through 0x446945, then applies it on this machine with LandingHomeTerritoryApply 0x45ccc4.

## How it is used

Called by the landing dialog 0x45ca25 when the local player confirms the pick; the receiver on the other machines is ReceiveLandingHomeTerritory 0x446843. 0x446945 sends nothing when the game is not networked.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi              ; 0x44681e-0x446822
i32 territory_number = argument 2                             ; 0x446823
i32 player_number = argument 1                                ; 0x446826
SendCommand 0x446945(player_number, 0x2e, territory_number, 0, 0)     # sends command 46, home (landing) territory, to the other machines; nothing when the game is not networked ; 0x446829-0x446831
LandingHomeTerritoryApply 0x45ccc4(player_number, territory_number)     # applies it on this machine ; 0x446836-0x446838
frame pop esi; pop ebx; pop ebp; ret 8                        ; 0x44683d-0x446840
```
