# 0x4436ab ColonyStockTotalsCoverAmount
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4436ab |
| Name | ColonyStockTotalsCoverAmount |
| Range | 0x4436ab-0x4436ef 68 sha256:4f2227e6c42673dc5058a2af1bba6f2d347d518047f72dadf7787f3f52df06bf |
| System | 13 |
| File | 13_interface/0x4436ab_ColonyStockTotalsCoverAmount.md |
| Status | written |
| Build order | 1 |
| Tracker | 1440 |
| Rules | UI U6.3 |
| Arguments | stdcall ret 0xc; colony:i32@[ebp+8] (player number 0 to 6); resource:i32@[ebp+0xc] (resource code 0 to 10); amount:i32@[ebp+0x10] (the amount needed) |
| Returns | i32@eax 1 when the colony's total covers the amount (signed comparison), else 0 |
| Reads | the 11 totals at [ebp-0x2c], filled by 0x4435f8 |
| Writes | the 11 totals at [ebp-0x2c] (through 0x4435f8) |
| Random | none |
| Calls | 0x4435f8 ColonyStockTotalsSum; 0x443684 MetalValueOfResourceAmounts |
| Called by | 0x447c7c BuildUnitDialogNeedsColorSet; 0x45c32e SelectBuildingDialogNeedsColorSet |
| Data | none |
| Tests |  |

## What it does

Returns 1 when a colony's stock of a resource, summed over all its territories (0x4435f8), is at least the given amount, else 0. For resource 4 (Iron) it compares the metal value of all the totals instead (0x443684: iron + 5 x steel + 5 x endurium + 10 x triidium).

## How it is used

Asked for a material that the territory holds too little of, with the territory's owner as the colony, to color the dialog's line yellow (the colony has enough elsewhere) or red.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x2c; push ebx; push esi     # 0x2c bytes of locals: the 11 totals ; 0x4436ab-0x4436b2
i32 amount = argument 3                                      ; 0x4436b3
i32 resource = argument 2     # resource code 0 to 10        ; 0x4436b6
ptr totals = address of local_0x2c     # 11 signed 32-bit totals, the total of resource r at totals + 4 x r ; 0x4436b9
ColonyStockTotalsSum 0x4435f8(argument 1, totals)     # fills the totals with the colony's stocks over all its territories ; 0x4436bc-0x4436c0
if resource == 4     # Iron                                  ; 0x4436c5-0x4436c8
    i32 metal_value = MetalValueOfResourceAmounts 0x443684(totals)     # iron x 1 + steel x 5 + endurium x 5 + triidium x 10 ; 0x4436ca-0x4436ce
    return 1 if amount <= metal_value (signed), else 0     # jumps to the frame exit ; 0x4436d3-0x4436db
end
return 1 if amount <= i32[totals + resource * 4] (signed), else 0 ; 0x4436dd-0x4436e4
frame pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0xc       ; 0x4436e7-0x4436ec
```
