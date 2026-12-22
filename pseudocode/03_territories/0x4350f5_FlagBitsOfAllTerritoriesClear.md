# 0x4350f5 FlagBitsOfAllTerritoriesClear
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4350f5 |
| Name | FlagBitsOfAllTerritoriesClear |
| Range | 0x4350f5-0x435117 34 sha256:1589e90e0235550f8b8a5f85833d4f902daf06a610971aa8e028f3da76afb459 |
| System | 3 |
| File | 03_territories/0x4350f5_FlagBitsOfAllTerritoriesClear.md |
| Status | written |
| Build order | 0 |
| Tracker | 1118 |
| Rules | Appendix .513146 |
| Arguments | stdcall ret 4; mask:u32@[ebp+8] (the bits to clear) |
| Returns | none |
| Reads | 0x4f241e+0x1c:u32 territory flags, territory records 0x4f241e-0x521e3e (112 records of 0x6ce bytes); 0x521e3e building records (the address is used as a number: the end of the territory records) |
| Writes | 0x4f241e+0x1c:u32 territory flags, territory records 0x4f241e-0x521e3e (112 records of 0x6ce bytes) |
| Random | none |
| Calls | none |
| Called by | 0x41eaf4 ComputerTaskForceOwnSeasAction; 0x41f6e7 ComputerPlayerLandGroupsNumber; 0x41f7ee ComputerPlayerRegionNeighborsCount; 0x422c72 RouteStepTowardDestination; 0x422f48 ReachableTerritoriesSearch; 0x422f9c RouteSearchToTarget; 0x4264ef SkirineenInformationPurchaseDialogInitialize; 0x427181 MercenaryLandingDialogInitialize; 0x433690 SelectedUnitDisbandCommand; 0x434387 UnitDropOnWorldMapTerritory; 0x434bed WorldMapViewPointerLeftButtonDown; 0x443e2a ShippingRouteTier; 0x443f96 ShipmentSupplierFind; 0x4506ff ComputerTaskForceAttackTargetChoose; 0x4557b6 SelectShipLaunchSiteDialogInitialize; 0x457e6b CombatReportPickerInitialize; 0x45c66a LandingPickPrepare; 0x45c808 LandingTimerTick; 0x45eebe |
| Data | none |
| Tests | T3-0x4350f5-01 |

## What it does

Clears the bits of the mask in the 32-bit flags value (+ 0x1c, so + 0x1e too) of all 112 territory records, whether in use or not.

## How it is used

Most callers pass 0x1000 << player to clear the search marks before a search (Appendix .513146); the dialogs 0x4264ef, 0x427181, 0x4557b6, 0x457e6b, 0x45c66a, 0x45c808 and 0x45eebe pass 6, the map-click code 0x433690, 0x434387 and 0x434bed pass 2, and 0x41eaf4 passes 0xe00.

## Pseudocode

```
frame push ebp; mov ebp, esp                                   ; 0x4350f5-0x4350f6
u32 keep = bitwise not argument 1 mask     # every bit except those of the mask ; 0x4350f8-0x4350fb
ptr territory = 0x4f241e     # territory 0 record              ; 0x4350fd
while territory < 0x521e3e (unsigned)     # all 112 territory records (they end where the building records start); test at the loop end ; 0x435102, 0x43510c-0x435111
    u32[territory + 0x1c] flags = u32[territory + 0x1c] flags & keep     # the whole 32-bit value, so + 0x1e (players 4 to 6) too ; 0x435104
    territory = territory + 0x6ce                               ; 0x435107
end
frame pop ebp; ret 4                                            ; 0x435113-0x435114
```
