# 0x4284eb BuildingBarSharesApply
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4284eb |
| Name | BuildingBarSharesApply |
| Range | 0x4284eb-0x428525 58 sha256:97a446c9678d7180325bcbc489da01db20d87fee70cd2d584281db78fe3990fd |
| System | 6 |
| File | 06_buildings/0x4284eb_BuildingBarSharesApply.md |
| Status | written |
| Build order | 0 |
| Tracker | 903 |
| Rules | B3 |
| Arguments | stdcall ret 8; building:ptr@[ebp+8] (building record, may be 0); shares:ptr@[ebp+0xc] (four 32-bit numbers: the shares % of bars 0 to 3; only the low byte of each is used) |
| Returns | none |
| Reads | shares + 0, + 4, + 8, + 0xc (u8 low byte of each share) |
| Writes | building + 0x19 (5 x u8 bar shares: bars 0 to 3 from the shares, bar 4 = 100 - their sum, 8-bit, wraps) |
| Random | none |
| Calls | none |
| Called by | 0x445c3f ReceiveBuildingBarShares; 0x445cb7 SendBuildingBarShares |
| Data | none |
| Tests | T3-0x4284eb-01 |

## What it does

Command 25, setting a building's bar shares (spec B3): when the building is given, bars 0 to 3 get the low bytes of the four shares and bar 4 gets 100 minus their sum, all 8-bit and wrapping. The lock bits are not read.

## How it is used

Run by the command 25 receiver 0x445c3f (shares unpacked from the packet's two 16-bit values) and locally by the sender 0x445cb7.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x4284eb-0x4284ec
ptr shares = argument 2     # four 32-bit numbers: the shares % of bars 0 to 3 ; 0x4284ee
ptr building = argument 1                                        ; 0x4284f1
if building != 0                                                 ; 0x4284f4-0x4284f6
    u8[building + 0x19] = u8[shares + 0]     # bar 0 share, low byte ; 0x4284f8-0x4284fa
    u8[building + 0x1a] = u8[shares + 4]     # bar 1 share       ; 0x4284fd-0x428500
    u8[building + 0x1b] = u8[shares + 8]     # bar 2 share       ; 0x428503-0x428506
    u8[building + 0x1c] = u8[shares + 0xc]     # bar 3 share     ; 0x428509-0x42850c
    u8 sum = trunc8(u8[shares + 0] + u8[shares + 4] + u8[shares + 8] + u8[shares + 0xc])     # 8-bit, wraps ; 0x42850f-0x428517
    u8[building + 0x1d] = trunc8(100 - sum)     # bar 4 takes the rest; 8-bit, wraps ; 0x42851a-0x42851e
end
frame pop ebp; ret 8                                             ; 0x428521-0x428522
```
