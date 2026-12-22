# 0x45bd3c SelectBuildingDialogDetailsShow
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45bd3c |
| Name | SelectBuildingDialogDetailsShow |
| Range | 0x45bd3c-0x45bfc7 651 sha256:2507ba5da9bb5f0bbd7794c8c4effe169defcc98c26f560142fa261caa652289 |
| System | 13 |
| File | 13_interface/0x45bd3c_SelectBuildingDialogDetailsShow.md |
| Status | written |
| Build order | 10 |
| Tracker | 1994 |
| Rules | UI U6.3 + Formulas 19 (.470621); Formulas 17; B2 |
| Arguments | stdcall ret 8; dialog:ptr@[ebp+8] (window of the Select Building dialog 12800); row:i32@[ebp+0xc] (the selected row of the list; nothing is done when it is not below the row count, signed) |
| Returns | none |
| Reads | 0x4af284:u32 row count of the Select Building list; 0x57f32c:u32 building type of each Select Building list row (indexed by row); 0x4af28c:u32 building type shown in the Select Building details (read back); 0x4979a4:ptr building table name pointer (40-byte records, by type); 0x47fa78:ptr local player record (passed to the price); 0x577f7c:ptr territory of the settlement view (+ 0x21 i8 terrain, passed to the price; the territory for the shipping estimate); 0x57f3d8:u32 shipping fee shown (read back); 0x4a1284:ptr text '%s cr.'; 0x4a1288:ptr text '%d Labor'; 0x4a111c:ptr resource name strings with units by resource number (1 to 10 read); 0x4af290:text '%d %s'; 0x4979c9:i8 building table byte 37 technology needed (0x4979a4 + 40 x type); 0x57f3bc:u32 technology shown (read back); 0x498bf8:ptr technology table + 0x14 name pointer (40-byte records); 0x4979bc:i8 building table bar codes (0x4979a4 + 0x18 + 40 x type, bytes 1 to 4 read); 0x4a1240:ptr bar product names by bar code; 0x4a128c:ptr text 'Nothing'; 0x4979b0:i8 building table + 0xc energy upkeep, low byte (0x4979a4 + 40 x type); 0x4a1290:ptr text 'Upkeep: %d Energy/turn'; 0x4a1294:ptr text 'Upkeep: None' |
| Writes | 0x4af28c:u32 building type shown in the Select Building details (the row's type); 0x57f3c4-0x57f3d8:u32 resource number of each material line, 5 slots for controls 22 to 26 (cleared to 0, then one per material shown); 0x57f3d8:u32 shipping fee shown (the larger of 0 and the estimate 0x444316); 0x57f3bc:u32 technology shown (building table byte 37; 0 for none); 0x57f3c0:u32 slot of the technology line (0 to 4; -1 when the building needs no technology) |
| Random | none |
| Calls | 0x45f34c; 0x465a55; 0x4295cd PriceOfBuildingType; 0x444316 MissingMaterialsShippingFeeEstimate; 0x441405 NumberToTextWithThousandsCommas; 0x461e8c |
| Called by | 0x45bfc7 SelectBuildingDialogListFill; 0x45c074 SelectBuildingDialogCommand |
| Data | buildings.csv; technologies.csv; strings.json |
| Tests |  |

## What it does

Fills the left side of the Select Building dialog for the type in the given row (UI .74308): 14 the name; 20 the credits of the price (0x4295cd for the local player) plus the larger of 0 and the shipping estimate of the materials the settlement view's territory lacks (0x444316), with thousands commas, as 'n cr.'; 21 'n Labor'; 22 on one line 'n <material>' per material 1 to 10 the price asks, then the technology needed, the rest of 22 to 26 blank; 28 to 31 the products of bars 1 to 4 ('Nothing' when none); 32 the energy upkeep or 'Upkeep: None'. It keeps the type, the shipping fee, the technology, the technology line's slot and each material line's resource for the label colors (0x45c32e).

## How it is used

The list fill 0x45bfc7 calls it for row 0 after selecting the first row (when the dialog opens and when Show All Buildings is toggled); the commands 0x45c074 call it with the list's current selection (LB_GETCURSEL) when the selection changes (list 6, LBN_SELCHANGE). SelectBuildingDialogNeedsColorSet 0x45c32e reads what it keeps (0x4af28c, 0x57f3d8, 0x57f3bc, 0x57f3c0, 0x57f3c4). No random draws, its callees' included.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x47c; push ebx; push esi; push edi ; 0x45bd3c-0x45bd47
i32 row = argument 2     # the selected row of the list          ; 0x45bd48
ptr dialog = argument 1     # window of the Select Building dialog 12800 ; 0x45bd4b
if row >= i32[0x4af284] (signed), go to done     # row count of the Select Building list ; 0x45bd4e-0x45bd54
u32[0x4af28c] = u32[0x57f32c + row * 4]     # building type shown in the details = building type of the row ; 0x45bd5a-0x45bd61
memset 0x45f34c(0x57f3c4, 0, 0x14)     # resource number of each material line, 5 slots, cleared to 0 ; 0x45bd66-0x45bd74
# control 14: the building's name
SetDlgItemTextA 0x465a55(dialog, 14, u32[0x4979a4 + u32[0x4af28c] * 40])     # building table name pointer ; 0x45bd77-0x45bd89
# i32 price[13] at [ebp-0x47c]: price[0] labor, price[1 + k] amount of resource k (k 0 credits to 10), price[12] technology
PriceOfBuildingType 0x4295cd(u32[0x47fa78], u32[0x4af28c], sx8(i8[u32[0x577f7c] + 0x21]), address of price)     # local player record; terrain of the settlement view's territory ; 0x45bd8e-0x45bdab
i32 fee = MissingMaterialsShippingFeeEstimate 0x444316(u32[0x577f7c], address of price[1])     # -1 when a material cannot be shipped ; 0x45bdb0-0x45bdc2
i32 zero = 0                                                     ; 0x45bdc5-0x45bdc7
if zero > fee (signed)                                           ; 0x45bdca-0x45bdd0
    ptr larger = address of zero                                 ; 0x45bdd2-0x45bdd5
else
    larger = address of fee                                      ; 0x45bdd7
end
u32[0x57f3d8] = u32[larger]     # shipping fee shown: the larger of 0 and the estimate ; 0x45bdda-0x45bddc
# control 20: "<credits + shipping> cr." with thousands commas
ptr number_text = NumberToTextWithThousandsCommas 0x441405(price[1] + u32[0x57f3d8], address of number_buffer [ebp-0x448]) ; 0x45bde1-0x45bdf5
sprintf 0x461e8c(address of line [ebp-0x408], u32[0x4a1284] "%s cr.", number_text) ; 0x45bdfa-0x45be0d
SetDlgItemTextA 0x465a55(dialog, 20, address of line)            ; 0x45be10-0x45be1a
# control 21: "<labor> Labor"
sprintf 0x461e8c(address of line, u32[0x4a1288] "%d Labor", price[0]) ; 0x45be1f-0x45be37
SetDlgItemTextA 0x465a55(dialog, 21, address of line)            ; 0x45be3a-0x45be44
# controls 22 on: one line per material 1 to 10 with a non-zero amount
i32 slot = 0                                                     ; 0x45be49
i32 index = 1     # the resource number                          ; 0x45be4b
while index < 11 (signed)     # tested at the end of each pass; the first pass always runs ; 0x45be91-0x45be94
    i32 amount = price[1 + index]     # [ebp + index * 4 - 0x478] ; 0x45be50
    if amount != 0                                               ; 0x45be57-0x45be59
        u32[0x57f3c4 + slot * 4] = index                         ; 0x45be5b
        sprintf 0x461e8c(address of line, 0x4af290 "%d %s", amount, u32[0x4a111c + index * 4])     # resource name with its unit ; 0x45be62-0x45be7b
        SetDlgItemTextA 0x465a55(dialog, 22 + slot, address of line) ; 0x45be7e-0x45be8a
        slot = slot + 1                                          ; 0x45be8f
    end
    index = index + 1                                            ; 0x45be90
end
# the technology needed, in the next slot
u32[0x57f3bc] = sx8(i8[0x4979c9 + u32[0x4af28c] * 40])     # technology shown = building table byte 37 ; 0x45be96-0x45bea6
if u32[0x57f3bc] != 0                                            ; 0x45beab-0x45bead
    u32[0x57f3c0] = slot     # slot of the technology line       ; 0x45beaf
    SetDlgItemTextA 0x465a55(dialog, 22 + slot, u32[0x498bf8 + u32[0x57f3bc] * 40])     # technology table name pointer ; 0x45beb5-0x45bec9
    slot = slot + 1                                              ; 0x45bece-0x45becf
else
    u32[0x57f3c0] = -1     # no technology line                  ; 0x45bed1
end
u8 line[0] = 0     # empty text                                  ; 0x45bedb
while slot < 5 (signed)     # blank the slots left, up to control 26 ; 0x45bee2-0x45bee5, 0x45bef9-0x45befc
    SetDlgItemTextA 0x465a55(dialog, 22 + slot, address of line) ; 0x45bee7-0x45bef3
    slot = slot + 1                                              ; 0x45bef8
end
# controls 28 on: what the building produces, bars 1 to 4
index = 1     # here the bar number                              ; 0x45befe
slot = 0                                                         ; 0x45bf03
while index < 5 (signed)     # tested at the end of each pass; the first pass always runs ; 0x45bf2f-0x45bf32
    i32 bar_code = sx8(i8[0x4979bc + u32[0x4af28c] * 40 + index])     # building table bar codes ; 0x45bf05-0x45bf14
    if bar_code != 0                                             ; 0x45bf18-0x45bf1a
        SetDlgItemTextA 0x465a55(dialog, 28 + slot, u32[0x4a1240 + bar_code * 4])     # bar product name ; 0x45bf1c-0x45bf28
        slot = slot + 1                                          ; 0x45bf2d
    end
    index = index + 1                                            ; 0x45bf2e
end
line[0] = 0                                                      ; 0x45bf34
while slot < 4 (signed)     # blank the slots left, up to control 31; "Nothing" in slot 0 ; 0x45bf3b-0x45bf3e, 0x45bf68-0x45bf6b
    if slot == 0                                                 ; 0x45bf40-0x45bf42
        SetDlgItemTextA 0x465a55(dialog, 28 + slot, u32[0x4a128c] "Nothing") ; 0x45bf44-0x45bf54
    else
        SetDlgItemTextA 0x465a55(dialog, 28 + slot, address of line) ; 0x45bf56-0x45bf62
    end
    slot = slot + 1                                              ; 0x45bf67
end
# control 32: the energy upkeep
i32 upkeep = sx8(i8[0x4979b0 + u32[0x4af28c] * 40])     # low byte of the building table's energy upkeep 16-bit value ; 0x45bf6d-0x45bf75
if upkeep != 0                                                   ; 0x45bf7d-0x45bf7f
    sprintf 0x461e8c(address of line, u32[0x4a1290] "Upkeep: %d Energy/turn", upkeep) ; 0x45bf81-0x45bf97
else
    sprintf 0x461e8c(address of line, u32[0x4a1294] "Upkeep: None", upkeep)     # the 0 is passed but not used ; 0x45bf99-0x45bfac
end
SetDlgItemTextA 0x465a55(dialog, 32, address of line)            ; 0x45bfaf-0x45bfb9
done: frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 8 ; 0x45bfbe-0x45bfc4
```
