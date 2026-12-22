# 0x44587e SendBuildingDemolish
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44587e |
| Name | SendBuildingDemolish |
| Range | 0x44587e-0x4458c0 66 sha256:389c6629de68a380932adfcbd8ac4e0960846a8fb31e6970dadb5df97adfd344 |
| System | 3 |
| File | 03_territories/0x44587e_SendBuildingDemolish.md |
| Status | written |
| Build order | 23 |
| Tracker | 1506 |
| Rules | G9; Formulas 36 |
| Arguments | stdcall ret 0xc; territory:ptr@[ebp+8] (territory record); square:i32@[ebp+0xc] (anchor square 0 to 35); unused:u32@[ebp+0x10] (sent and passed on, never read; every caller passes 0) |
| Returns | none (eax is left as 0x428caa left it) |
| Reads | 0x4ed50c:player records of 0x25e bytes (the address is used as a number: the owner's record); territory + 0x1a (i16 territory number), + 0x20 (i8 owner) |
| Writes | none (0x428caa writes) |
| Random | none |
| Calls | 0x446945 SendCommand; 0x428caa BuildingDemolishWithRefund |
| Called by | 0x414a20 ComputerPlayerEmptyTerritoriesRaze; 0x417c5c DefenseMinisterTerritoryChoose; 0x4339cd DemolishClickOnSettlementSquare |
| Data | none |
| Tests | T3-0x44587e-01 |

## What it does

Demolishes the building on a square (spec G9, command 22): it first sends command 22 from the territory's owner with the territory number and the square (0x446945, which sends only in a network game), whether or not a building is there, then runs the demolition with refund 0x428caa on this machine, the refund going to the owner.

## How it is used

Called by the Demolish click 0x4339cd after the confirmation (Formulas 36) and by the computer players 0x414a20 and 0x417c5c. The receiver is 0x445841.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x44587e-0x445883
u32 unused = argument 3     # passed on, never read; every caller passes 0 ; 0x445884
i32 square = argument 2     # anchor square 0 to 35            ; 0x445887
ptr territory = argument 1     # territory record              ; 0x44588a
SendCommand 0x446945(sx8(i8[territory + 0x20]), 0x16, sx16(i16[territory + 0x1a]), square, unused)     # sends command 22 from the owner: territory number, square; sent whether or not a building is there ; 0x44588d-0x44589b
BuildingDemolishWithRefund 0x428caa(0x4ed50c + sx8(i8[territory + 0x20]) * 0x25e, territory, square, unused)     # on this machine; the owner's player record, product signed, lower 32 bits kept ; 0x4458a0-0x4458b4
frame pop edi; pop esi; pop ebx; pop ebp; ret 0xc                ; 0x4458b9-0x4458bd
```
