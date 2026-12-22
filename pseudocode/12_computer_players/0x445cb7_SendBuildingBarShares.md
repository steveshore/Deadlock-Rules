# 0x445cb7 SendBuildingBarShares
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x445cb7 |
| Name | SendBuildingBarShares |
| Range | 0x445cb7-0x445cf5 62 sha256:a29986a8552b3eae423591ec814b8cb93cef28435d4ced49e8ccca99a040e563 |
| System | 12 |
| File | 12_computer_players/0x445cb7_SendBuildingBarShares.md |
| Status | written |
| Build order | 23 |
| Tracker | 1518 |
| Rules | F33.16; B3 |
| Arguments | stdcall ret 0xc; territory:ptr@[ebp+8] (territory record of the building; its owner is the sender); building:ptr@[ebp+0xc] (building record); shares:ptr@[ebp+0x10] (four 32-bit numbers: the shares % of bars 0 to 3) |
| Returns | none (eax is left as BuildingBarSharesApply 0x4284eb left it) |
| Reads | territory+0x20:i8 owner; building+0:u16 building identifier; shares+0, +4, +8, +0xc:u32 shares % of bars 0 to 3 |
| Writes | none (BuildingBarSharesApply 0x4284eb writes) |
| Random | none |
| Calls | 0x446945 SendCommand; 0x4284eb BuildingBarSharesApply |
| Called by | 0x417800 ComputerPlayerOpeningScriptRun; 0x41844c CommerceMinisterBarSharesSet; 0x4192ff LaborMinisterBarSharesSet; 0x419b33 TechnologyMinisterBarSharesSet; 0x41afa1 WarMinisterBarSharesSet; 0x457318 BuildingProductionDialogCommand |
| Data | none |
| Tests | T3-0x445cb7-01 |

## What it does

Sets a building's production bar shares (command 25): it sends the command from the territory's owner with the building identifier and the four shares packed two to a 16-bit value ((bar 1 << 8) | bar 0 and (bar 3 << 8) | bar 2, not masked) through 0x446945 (which sends only in a network game), then applies them on this machine with BuildingBarSharesApply 0x4284eb.

## How it is used

Called by the computer players' routines 0x417800, 0x41844c, 0x4192ff, 0x419b33 and 0x41afa1 and by 0x457318; the other machines apply the command through ReceiveBuildingBarShares 0x445c3f.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi               ; 0x445cb7-0x445cbb
ptr shares = argument 3     # four 32-bit numbers: the shares % of bars 0 to 3 ; 0x445cbc
ptr building = argument 2                                        ; 0x445cbf
u32 shares_of_bars_2_and_3 = (u32[shares + 0xc] << 8) | u32[shares + 8]     # bar 3 in the high byte, bar 2 in the low byte; not masked ; 0x445cc2-0x445cc8
u32 shares_of_bars_0_and_1 = (u32[shares + 4] << 8) | u32[shares + 0]     # bar 1 in the high byte, bar 0 in the low byte; not masked ; 0x445ccb-0x445cd2
SendCommand 0x446945(sx8(i8[argument 1 + 0x20]), 0x19, zx16(u16[building + 0]), shares_of_bars_0_and_1, shares_of_bars_2_and_3)     # sends command 25 from the territory's owner with the building identifier (only in a network game) ; 0x445cd4-0x445ce3
BuildingBarSharesApply 0x4284eb(building, shares)     # applies it on this machine ; 0x445ce8-0x445cea
frame pop esi; pop ebx; pop ebp; ret 0xc                       ; 0x445cef-0x445cf2
```
