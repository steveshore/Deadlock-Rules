# 0x445d30 SendBuildingSettings
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x445d30 |
| Name | SendBuildingSettings |
| Range | 0x445d30-0x445d69 57 sha256:7ac08f0e9704772e4e6af75e865aa33c69f1a08fe2a52eaf05fdf49bab127b7b |
| System | 6 |
| File | 06_buildings/0x445d30_SendBuildingSettings.md |
| Status | written |
| Build order | 23 |
| Tracker | 1520 |
| Rules | B5; F33.14; F33.15; F33.16 |
| Arguments | stdcall ret 8; territory:ptr@[ebp+8] (territory record of the building); building:ptr@[ebp+0xc] (building record, its new settings already written) |
| Returns | none (eax is left as 0x428525 left it) |
| Reads | territory + 0x20 (i8 owner); building + 0 (u16 building identifier), + 0x2 (i16 flags value), + 0x10 (i16 launch ocean territory number) |
| Writes | none (0x428525 writes the same values back) |
| Random | none |
| Calls | 0x446945 SendCommand; 0x428525 BuildingSettingsApply |
| Called by | 0x419d08 TechnologyMinisterBuildingsSwitchOn; 0x419d6a ComputerPlayerResearchBuildingsShutDown; 0x41a430 WarMinisterUnitsQueueInBuildings; 0x41d6f8 WarMinisterTaskForceLaunchOceanSet; 0x457318 BuildingProductionDialogCommand; 0x45b3d0 ConstructionSiteDialogCommand |
| Data | none |
| Tests |  |

## What it does

Sends command 26, building settings (spec B5, B15), with the territory's owner, the building's identifier, its flags 16-bit value (+0x2) and its launch ocean (+0x10) (0x446945, which sends only in a network game), then applies the same values on this machine with 0x428525, which writes them back unchanged and re-runs the territory's automatic assignment.

## How it is used

The caller changes the building's settings first and then calls it: the Building Production screen's OK (0x457318), the construction-site box's Shut Down box (0x45b3d0, which flips flag bit 0x4), the computer players' Tech minister (0x419d08 switch on, 0x419d6a labs shut down), unit orders (0x41a430) and the ship launch ocean of a task force (0x41d6f8).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                           ; 0x445d30-0x445d33
ptr building = argument 2     # building record                  ; 0x445d34
ptr territory = argument 1     # territory record of the building ; 0x445d47
SendCommand 0x446945(sx8(i8[territory + 0x20]), 0x1a, zx16(u16[building]), sx16(i16[building + 0x2]), sx16(i16[building + 0x10]))     # sends command 26: owner, building identifier, flags 16-bit value, launch ocean ; 0x445d37-0x445d45, 0x445d4a-0x445d4f
BuildingSettingsApply 0x428525(building, sx16(i16[building + 0x2]), sx16(i16[building + 0x10]))     # then applies the same values on this machine ; 0x445d54-0x445d5f
frame pop ebx; pop ebp; ret 8                                    ; 0x445d64-0x445d66
```
