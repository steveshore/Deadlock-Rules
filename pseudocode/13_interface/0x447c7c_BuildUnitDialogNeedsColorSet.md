# 0x447c7c BuildUnitDialogNeedsColorSet
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x447c7c |
| Name | BuildUnitDialogNeedsColorSet |
| Range | 0x447c7c-0x447db0 308 sha256:48d31a6386a7c4292418ea92eac3c122118d0b1acbe66836717d56db7c902ec6 |
| System | 13 |
| File | 13_interface/0x447c7c_BuildUnitDialogNeedsColorSet.md |
| Status | written |
| Build order | 2 |
| Tracker | 1588 |
| Rules |  + UI U6.3 |
| Arguments | stdcall ret 0xc; dialog:u32@[ebp+8] (the Build Unit dialog window; not read); device_context:u32@[ebp+0xc] (the label's device context, wParam of WM_CTLCOLORSTATIC); label_window:u32@[ebp+0x10] (the label control, lParam) |
| Returns | u32@eax the brush from DialogLabelBackgroundBrushChoose 0x43b177 (a hollow brush), returned to Windows |
| Reads | 0x4dd8e0:u32 background tile bitmap (128 x 64); 0x47fa78:ptr local player record (+ 0 i8 player number, + 0xc i32 treasury); 0x480894:i32 build_unit_shown_type, the unit type shown; 0x498798:i32 unit cost table, 11 amounts per type (44-byte records; amount 0 credits, amount k resource k); 0x57497c:i32 build_unit_technology_row, the need line (0 to 3, control 24 + row) showing the technology, or -1 for none; 0x574980:i32 build_unit_technology_needed, the unit type's technology; 0x498be4:i16 technology table + 0 known-by-player bits (40-byte records); 0x574984-0x574998:i32 need_row_resources, the resource shown on need line 24 + slot (slots 0 to 2 read); 0x574998:ptr build_unit_territory, the territory record of the building whose queue is being filled; territory + 0x20 (i8 owner), + 0x3a + 4 x resource (i32 stock) |
| Writes | none (the text color of the label's device context, through SetTextColor) |
| Random | none |
| Calls | 0x43b177 DialogLabelBackgroundBrushChoose; 0x465935; 0x465afd; 0x443684 MetalValueOfResourceAmounts; 0x4436ab ColonyStockTotalsCoverAmount |
| Called by | 0x447db0 BuildUnitDialogProcedure |
| Data | none |
| Tests |  |

## What it does

Colors Build Unit's need lines when a label is painted: the price line (22) red when the local treasury is below the unit type's bare credit price; the technology line red when the local colony does not know the technology; a material line (24 to 26) whose resource the territory holds less of than the cost table amount (for Iron its metal value, 0x443684) yellow when the owner's colony totals cover it (0x4436ab) and red otherwise. The labor line (23), line 27 as a material and every other control keep the default color; every compare is signed.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x447c7c-0x447c81
u32 device_context = argument 2     # the label's device context (wParam of WM_CTLCOLORSTATIC) ; 0x447c82
u32 label_window = argument 3     # the label control (lParam)   ; 0x447c85
u32 brush = DialogLabelBackgroundBrushChoose 0x43b177(device_context, label_window, u32[0x4dd8e0] background_tile_bitmap)     # tiles the label, transparent text, a hollow brush ; 0x447c88-0x447c95
i32 control_id = GetWindowLongA 0x465935(label_window, -12)     # GWL_ID ; 0x447c97-0x447c9a
if control_id - 22 == 0     # control 22, the price line          ; 0x447c9f-0x447ca4
    ptr player = u32[0x47fa78] local_player_record               ; 0x447cb8
    if i32[player + 0xc] < i32[0x498798 + (i32[0x480894] build_unit_shown_type * 11) * 4] (signed)     # the treasury is below the bare price, cost table amount 0 (11 x type: signed, lower 32 bits kept) ; 0x447cbd-0x447cce
        SetTextColor 0x465afd(device_context, 0x0000ff)     # red; then the jump to the end ; 0x447cd4-0x447cdf
    end
else if control_id - 23 == 0     # control 23, the labor line: no color ; 0x447ca6-0x447ca7
    # nothing
else if control_id - 24 < 4 (unsigned)     # controls 24 to 27, the material and technology lines (dec, then sub 4 borrows) ; 0x447cad-0x447cb1
    i32 need_line = control_id - 24                              ; 0x447ce4
    if need_line == i32[0x57497c] build_unit_technology_row     # the technology line ; 0x447ce7-0x447ced
        ptr local_player = u32[0x47fa78]                         ; 0x447cef
        i32 player_bit = 1 << (u8[local_player + 0] & 31)     # the player number; shl uses the low 5 bits of the count ; 0x447cf4-0x447cfb
        if sx16(i16[0x498be4 + i32[0x574980] build_unit_technology_needed * 40]) & player_bit == 0     # the colony does not know the technology ; 0x447cfd-0x447d0f
            SetTextColor 0x465afd(device_context, 0x0000ff)     # red; then the jump to the end ; 0x447d15-0x447d20
        end
    else
        if control_id == 27                                      ; 0x447d25-0x447d28
            i32 resource = 0     # control 27 is never colored as a material ; 0x447d2a-0x447d2c
        else
            i32 resource = i32[0x574984 + need_line * 4] need_row_resources     # the resource shown on this line, 0 for none ; 0x447d2e
        end
        if resource == 4     # Iron: the territory's metal value     ; 0x447d35-0x447d38
            i32 held = MetalValueOfResourceAmounts 0x443684(u32[0x574998] build_unit_territory + 0x3a)     # Iron + 5 x Steel + 5 x Endurium + 10 x Triidium; then the jump ; 0x447d3a-0x447d48
        else
            i32 held = i32[u32[0x574998] + 0x3a + resource * 4]     # the territory's stock (slot 0 when resource is 0) ; 0x447d4a-0x447d4f
        end
        if resource != 0                                         ; 0x447d53-0x447d55
            i32 amount_needed = i32[0x498798 + (i32[0x480894] * 11) * 4 + resource * 4]     # cost table amount of the resource (11 x type: signed, lower 32 bits kept) ; 0x447d57-0x447d5e
            if held < amount_needed (signed)                     ; 0x447d65-0x447d68
                i32 colony_covers = ColonyStockTotalsCoverAmount 0x4436ab(sx8(i8[u32[0x574998] + 0x20]), resource, i32[0x498798 + (i32[0x480894] * 11) * 4 + resource * 4])     # owner of the territory, resource, the cost table amount read again ; 0x447d6a-0x447d86
                if colony_covers != 0                            ; 0x447d8b-0x447d8d
                    SetTextColor 0x465afd(device_context, 0x00ffff)     # yellow: the colony holds enough elsewhere; then the jump to the end ; 0x447d8f-0x447d9a
                else
                    SetTextColor 0x465afd(device_context, 0x0000ff)     # red ; 0x447d9c-0x447da2
                end
            end
        end
    end
else
    nothing     # no color: any other control keeps the default color; the jump to the end ; 0x447cb3
end
return brush                                               ; 0x447da7
frame pop edi; pop esi; pop ebx; pop ebp; ret 0xc                ; 0x447da9-0x447dad
```
