# 0x448edc SettlementRoadsRebuild
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x448edc |
| Name | SettlementRoadsRebuild |
| Range | 0x448edc-0x448f48 108 sha256:c691984d378388a97f52ae263a0d24b02442419399b9549ebb047bb2c4cc30e4 |
| System | 3 |
| File | 03_territories/0x448edc_SettlementRoadsRebuild.md |
| Status | written |
| Build order | 2 |
| Tracker | 1618 |
| Rules | W4 |
| Arguments | stdcall ret 4; territory:ptr@[ebp+8] (territory record) |
| Returns | none |
| Reads | territory+0x154 + 32 x square:ptr building on each of the 36 squares (square record + 0x14, 0 for none); building+4:u8 type (0 for a free record) |
| Writes | territory+0x150 + 32 x square:u8 road links of each of the 36 squares (square record + 0x10, cleared) |
| Random | none |
| Calls | 0x428d62 BuildingOfFamilyFind; 0x448dbe SettlementRoadCostSearchStart; 0x448e01 SettlementRoadPathLay |
| Called by | 0x428caa BuildingDemolishWithRefund; 0x429329 BuildingStart; 0x4294c2 AutomaticBuildingPlace; 0x42a312 TerritoryProductionBarsApply |
| Data | none |
| Tests |  |

## What it does

Clears the road links of all 36 squares; then, when the territory has a Housing (first square of family 13 by 0x428d62), lays a road from every other square that holds a building record in use, in square order 0 to 35, to the Housing square: cost search 0x448dbe from the Housing square to the square, then 0x448e01 from the square back.

## How it is used

Roads laid earlier cost 1 a step in later searches and a later road stops where it meets one, so the square order shapes the network. Called when a building is demolished (0x428caa), started (0x429329) or placed automatically (0x4294c2), and from 0x42a312.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx, esi, edi                 ; 0x448edc-0x448ee1
ptr territory = argument 1                                       ; 0x448ee2
i32 square = 0                                                   ; 0x448ee5
while square < 36 (signed)     # tested after each pass          ; 0x448ef5-0x448ef8
{
    u8[territory + 0x140 + square * 32 + 0x10] = 0     # road links of every square cleared ; 0x448ee7-0x448eec
    square = square + 1                                          ; 0x448ef4
}
i32 housing_square = BuildingOfFamilyFind 0x428d62(territory, 13, 0)     # first square with a Housing (family 13), finished or not ; 0x448efa-0x448f04
if housing_square == -1, return     # no Housing: no roads       ; 0x448f06-0x448f09
square = 0                                                       ; 0x448f0b
while square < 36 (signed)     # tested after each pass          ; 0x448f3c-0x448f3f
{
    ptr record = territory + 0x140 + square * 32                 ; 0x448f0d-0x448f14
    if u32[record + 0x14] != 0 and u8[u32[record + 0x14] + 4] != 0 and square != housing_square     # a building on the square, its record in use (type byte + 4), not the Housing square ; 0x448f19-0x448f2a
    {
        SettlementRoadCostSearchStart 0x448dbe(territory, housing_square, square)     # costs from the Housing square toward this square ; 0x448f2c-0x448f2f
        SettlementRoadPathLay 0x448e01(territory, square)     # road from this square back toward the Housing ; 0x448f34-0x448f36
    }
    square = square + 1                                          ; 0x448f3b
}
frame pop edi, esi, ebx; pop ebp; ret 4                          ; 0x448f41-0x448f45
```
