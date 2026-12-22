# 0x45c32e SelectBuildingDialogNeedsColorSet
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45c32e |
| Name | SelectBuildingDialogNeedsColorSet |
| Range | 0x45c32e-0x45c497 361 sha256:6baa69e344b86b4660421f506eb251df3d8efb8636ddba9111a14f439a78f0fe |
| System | 13 |
| File | 13_interface/0x45c32e_SelectBuildingDialogNeedsColorSet.md |
| Status | written |
| Build order | 2 |
| Tracker | 1999 |
| Rules |  |
| Arguments | stdcall ret 8; device_context:ptr@[ebp+8]; control:ptr@[ebp+0xc] (the text control's window) |
| Returns | u32@eax the hollow brush returned by 0x43b177 |
| Reads | 0x4af28c:u32 building type shown in the Select Building details; 0x497f1c:i32 building cost table (11 amounts per building type, 44-byte rows: + 0 credits, + 4 x k resource k); 0x47fa78:ptr local player record (+ 0 u8 player number, + 0xc i32 credits); 0x57f3d8:i32 shipping fee shown; 0x57f3c0:i32 slot of the technology line (-1 none); 0x57f3bc:u32 technology shown; 0x498be4:i16 technology table + 0 known-by-player bits (40-byte records); 0x57f3c4:i32 resource number of each material line (by slot, 0 none); 0x577f7c:ptr territory of the settlement view (+ 0x3a + 4 x resource i32 stock, + 0x20 i8 owner); 0x4dd8e0:u32 background tile bitmap (passed to 0x43b177) |
| Writes | none |
| Random | none |
| Calls | 0x465935; 0x465afd; 0x443684 MetalValueOfResourceAmounts; 0x4436ab ColonyStockTotalsCoverAmount; 0x43b177 DialogLabelBackgroundBrushChoose |
| Called by | 0x45c497 SelectBuildingDialogProcedure |
| Data | buildings.csv; technologies.csv; dialogs.json#dialogs.12800 |
| Tests |  |

## What it does

Answers WM_CTLCOLORSTATIC of the Select Building dialog: black text, but the price (20), technology and material lines (22 to 26) turn red when the colony cannot meet the need, and yellow when its credits cover the price but not the shipping or a material must come from its other territories. It returns the hollow label brush of 0x43b177, which also tiles the background under the text.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi ; 0x45c32e-0x45c333
ptr device_context = argument 1 ; 0x45c334-0x45c337
i32 control = GetWindowLongA 0x465935(argument 2, -12)     # GWL_ID: the id of the text control ; 0x45c339-0x45c343
SetTextColor 0x465afd(device_context, 0)     # black ; 0x45c345-0x45c348
# 0x497f1c + 44 x building type is the building cost table row of the type: 11 32-bit amounts, + 0 credits, + 4 x k resource k; 0x4af28c is the building type shown
if control == 20     # the price ; 0x45c34d-0x45c352
    if i32[0x497f1c + u32[0x4af28c] * 44] > i32[u32[0x47fa78] + 0xc] (signed)     # 0x47fa78 local player record, + 0xc credits ; 0x45c361-0x45c378
        SetTextColor 0x465afd(device_context, 0xff)     # red ; 0x45c37a-0x45c385
    else if i32[0x497f1c + u32[0x4af28c] * 44] + i32[0x57f3d8] > i32[u32[0x47fa78] + 0xc] (signed)     # 0x57f3d8 shipping fee shown ; 0x45c38a-0x45c3a7
        SetTextColor 0x465afd(device_context, 0xffff)     # yellow ; 0x45c3ad-0x45c3b8
    end
else if control - 22 < 5 (unsigned)     # controls 22 to 26: the materials, then the technology; any other control stays black ; 0x45c354-0x45c35c
    i32 slot = control - 22 ; 0x45c3bd
    if slot == i32[0x57f3c0]     # 0x57f3c0 slot of the technology line, -1 when there is none ; 0x45c3c0-0x45c3c6
        u32 player_bit = 1 << (u8[u32[0x47fa78] + 0x0] & 31)     # local player record + 0 player number ; 0x45c3c8-0x45c3d4
        if (sx16(i16[0x498be4 + u32[0x57f3bc] * 40]) & player_bit) == 0     # 0x57f3bc technology shown; 0x498be4 technology table + 0 known-by-player bits ; 0x45c3d6-0x45c3e9
            SetTextColor 0x465afd(device_context, 0xff)     # red: the colony does not have the technology ; 0x45c3ef-0x45c3fa
        end
    else
        # i32 resource: the resource number of the line
        if control == 26     # the fifth line, when it is not the technology line ; 0x45c3ff-0x45c402
            i32 resource = 0     # this line is never colored ; 0x45c404-0x45c406
        else
            resource = i32[0x57f3c4 + slot * 4]     # 0x57f3c4 resource number of each material line, 0 for none ; 0x45c408
        end
        if resource == 4     # Iron ; 0x45c40f-0x45c412
            i32 held = MetalValueOfResourceAmounts 0x443684(u32[0x577f7c] + 0x3a)     # 0x577f7c territory of the settlement view, + 0x3a stock; Iron + 5 x Steel + 5 x Endurium + 10 x Triidium ; 0x45c414-0x45c422
        else
            held = i32[u32[0x577f7c] + 0x3a + resource * 4]     # the territory's stock of the resource ; 0x45c424-0x45c429
        end
        if resource != 0 ; 0x45c42d-0x45c42f
            if held < i32[0x497f1c + u32[0x4af28c] * 44 + resource * 4] (signed) ; 0x45c431-0x45c442
                u32 colony_has_enough = ColonyStockTotalsCoverAmount 0x4436ab(sx8(i8[u32[0x577f7c] + 0x20]), resource, u32[0x497f1c + u32[0x4af28c] * 44 + resource * 4])     # territory + 0x20 owner; the stock of all its territories ; 0x45c444-0x45c460
                if colony_has_enough != 0 ; 0x45c465-0x45c467
                    SetTextColor 0x465afd(device_context, 0xffff)     # yellow ; 0x45c469-0x45c474
                else
                    SetTextColor 0x465afd(device_context, 0xff)     # red ; 0x45c476-0x45c47c
                end
            end
        end
    end
end
return DialogLabelBackgroundBrushChoose 0x43b177(device_context, argument 2, u32[0x4dd8e0])     # 0x4dd8e0 background tile bitmap; its brush is the result ; 0x45c481-0x45c48b
frame pop edi; pop esi; pop ebx; pop ebp; ret 8 ; 0x45c490-0x45c494
```
