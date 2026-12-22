# 0x4457ff SendBuildingStart
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4457ff |
| Name | SendBuildingStart |
| Range | 0x4457ff-0x445841 66 sha256:88d251c92e6c2937c6691b540833247624d5a95c2554b30ba6a58606ce5f8aaa |
| System | 3 |
| File | 03_territories/0x4457ff_SendBuildingStart.md |
| Status | written |
| Build order | 23 |
| Tracker | 1504 |
| Rules | G12; F33.8; Formulas 19 (.463555) |
| Arguments | stdcall ret 0xc; territory:ptr@[ebp+8] (territory record); type:i32@[ebp+0xc] (building type); square:i32@[ebp+0x10] (anchor square 0 to 35) |
| Returns | ptr@eax the new building record, or 0 when it was not started (then nothing is sent) |
| Reads | territory + 0x1a (i16 territory number), + 0x20 (i8 owner); building + 0 (u16 building number) |
| Writes | none (0x429329 writes) |
| Random | none |
| Calls | 0x429329 BuildingStart; 0x446945 SendCommand |
| Called by | 0x41372f ComputerPlayerMinisterBuildingPlace; 0x413bae ComputerPlayerExtraDefensesPlace; 0x416039 ComputerPlayerBuildUpBuildingStart; 0x417800 ComputerPlayerOpeningScriptRun; 0x429495; 0x435e0a BuildingSetDownClickOnSettlementSquare |
| Data | none |
| Tests | T3-0x4457ff-01 |

## What it does

Starts a building (spec G12, command 21): it starts it on this machine first (0x429329) and, only when a building was made, sends command 21 from the territory's owner with (type << 8 | territory number), the new building's number and the square (0x446945, which sends only in a network game). It returns what 0x429329 returned.

## How it is used

Called by the settlement screen's set-down of a picked building 0x435e0a, by the computer players (0x41372f, 0x413bae, 0x416039, 0x417800; spec F33.8) and by 0x429495, which nothing calls. The receiver is 0x445782.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x4457ff-0x445804
i32 type = argument 2     # building type                      ; 0x445805
ptr territory = argument 1     # territory record              ; 0x445808
ptr building = BuildingStart 0x429329(territory, type, argument 3)     # started on this machine first; 0 when not ; 0x44580b-0x445815
if building != 0                                                 ; 0x445817-0x445819
    SendCommand 0x446945(sx8(i8[territory + 0x20]), 0x15, (type << 8) | sx16(i16[territory + 0x1a]), zx16(u16[building]), argument 3)     # sends command 21 from the owner: type << 8 | territory number, the new building's number, the square; the shift wraps ; 0x44581b-0x445833
end
return building                                                  ; 0x445838
frame pop edi; pop esi; pop ebx; pop ebp; ret 0xc                ; 0x44583a-0x44583e
```
