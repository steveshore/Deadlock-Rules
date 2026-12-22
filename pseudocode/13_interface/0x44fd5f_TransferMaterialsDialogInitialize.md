# 0x44fd5f TransferMaterialsDialogInitialize
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44fd5f |
| Name | TransferMaterialsDialogInitialize |
| Range | 0x44fd5f-0x44ff1b 444 sha256:1e992704ab8ba60794006d418b449444640084fb3ca8a9963ea85ec0b51ede40 |
| System | 13 |
| File | 13_interface/0x44fd5f_TransferMaterialsDialogInitialize.md |
| Status | written |
| Build order | 3 |
| Tracker | 1774 |
| Rules | R7 |
| Arguments | stdcall ret 8; dialog:ptr@[ebp+8] (window handle of the Transfer Materials dialog 14100); target_territory_number:i32@[ebp+0xc] (the WM_INITDIALOG long parameter: the number of the territory the stockpile was dropped on, territory +0x1a read signed by the drop 0x434904) |
| Returns | none |
| Reads | 0x4d1e80:u32 resource number of the stockpile on the pointer; 0x4d1e84:u32 territory number the stockpile was picked up from; 0x4f241e:territory records, 0x6ce bytes each (the address is used as a number; the record starts with the territory's name); 0x57e49c:ptr source territory record (read back); 0x57e4a0:ptr target territory record (read back); 0x57e4a4:i32 resource number (read back); 0x57e494:i32 shipping price per unit (read back); territory+0x20:u8 owner (compared as bytes for the source and the target; the target's read sign-extended for the race); 0x4ed50e:i8 player records + 2 race (0x25e-byte records from 0x4ed50c); 0x4a10c4:ptr resource name strings by resource code; 0x4a1068:ptr race name strings (one pointer per race); 0x4a181c:ptr text 'Transferring Materials'; 0x4a1820:ptr text 'Transferring %s from %s to %s.'; 0x4a1824:ptr text 'Price per unit:'; 0x4a1828:ptr text 'Selling Materials'; 0x4a182c:ptr text 'Offering to sell some of our %s in %s to the %s.'; 0x4a1830:ptr text 'Sale price offered:' |
| Writes | 0x57e4a4:i32 resource number (from 0x4d1e80); 0x57e49c:ptr source territory record (from 0x4d1e84); 0x57e4a0:ptr target territory record (from the argument); 0x57e494:i32 shipping price per unit (0x443f34 from the source to the target) |
| Random | none |
| Calls | 0x443f34 ShippingPriceBetweenTerritories; 0x465aaf; 0x461e8c; 0x465a55; 0x465a5b; 0x44fbec TransferMaterialsDialogTotalCostUpdate; 0x465a61; 0x4659c5; 0x465a1f; 0x4659f5; 0x441339 DialogPlaceCenteredUpperThird |
| Called by | 0x44ff1b TransferMaterialsDialogProcedure |
| Data | dialogs.json#dialogs.14100; strings.json#tables.string_pointers |
| Tests |  |

## What it does

Sets up the Transfer Materials dialog for a stockpile dropped on another territory: it keeps the resource, the source and target territory records and the shipping price per unit (0x443f34) in 0x57e494-0x57e4a4; between territories of the same owner it is titled Transferring Materials and removes the price edit 11 and its label 15, otherwise it is titled Selling Materials with the buyer's race in text 8 and the price edit starting at 1. In both the amount edit 10 starts at 0, Total Cost is shown through 0x44fbec, and the amount edit gets the focus with its text selected before the dialog is placed.

## How it is used

Called only from the dialog procedure 0x44ff1b on WM_INITDIALOG, which returns 0 so that the focus set here stays; the cells it fills are read by 0x44fbec and 0x44fc4d.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, 0xffffff00; push ebx      ; 0x44fd5f-0x44fd68
# local_0x100 is line_text: a 256-byte text buffer at [ebp - 0x100]
ptr dialog = argument 1     # window of the Transfer Materials dialog 14100 ; 0x44fd69
u32[0x57e4a4] resource_number = u32[0x4d1e80] dropped_resource_number ; 0x44fd6c-0x44fd71
u32[0x57e49c] source_territory = 0x4f241e + u32[0x4d1e84] dropped_source_territory_number * 0x6ce     # territory record (signed multiply, lower 32 bits kept) ; 0x44fd76-0x44fd86
u32[0x57e4a0] target_territory = 0x4f241e + argument 2 target_territory_number * 0x6ce     # the WM_INITDIALOG long parameter: the drop's target territory number (signed multiply, lower 32 bits kept) ; 0x44fd8b-0x44fd98
u32[0x57e494] shipping_price_per_unit = ShippingPriceBetweenTerritories 0x443f34(u32[0x57e49c], u32[0x57e4a0]) ; 0x44fd9d-0x44fdae
if u8[u32[0x57e49c] + 0x20] == u8[u32[0x57e4a0] + 0x20]     # the two territories have the same owner ; 0x44fdb3-0x44fdc4
{
    SetWindowTextA 0x465aaf(dialog, u32[0x4a181c] text "Transferring Materials")     # the title ; 0x44fdca-0x44fdd1
    # sprintf: cdecl, the caller removes 20 bytes; a territory record starts with the territory's name
    call 0x461e8c(address of line_text, u32[0x4a1820] text "Transferring %s from %s to %s.", u32[0x4a10c4 + u32[0x57e4a4] * 4] resource name, u32[0x57e49c] source territory name, u32[0x57e4a0] target territory name)     # C runtime sprintf ; 0x44fdd6-0x44fe00
    SetDlgItemTextA 0x465a55(dialog, 8, address of line_text)    ; 0x44fe03-0x44fe0d
    SetDlgItemInt 0x465a5b(dialog, 10, 0, 0)     # the amount edit starts at 0, unsigned ; 0x44fe12-0x44fe19
    SetDlgItemTextA 0x465a55(dialog, 15, u32[0x4a1824] text "Price per unit:")     # removed below before it is ever seen ; 0x44fe1e-0x44fe27
    SetDlgItemInt 0x465a5b(dialog, 11, u32[0x57e494], 0)     # the shipping price per unit into the price edit, unsigned; removed below before it is ever seen ; 0x44fe2c-0x44fe37
    TransferMaterialsDialogTotalCostUpdate 0x44fbec(dialog)     # Total Cost: amount 0 x shipping price per unit ; 0x44fe3c-0x44fe3d
    DestroyWindow 0x4659c5(GetDlgItem 0x465a61(dialog, 11))     # removes the price edit ; 0x44fe42-0x44fe4b
    DestroyWindow 0x4659c5(GetDlgItem 0x465a61(dialog, 15))     # removes its label ; 0x44fe50-0x44fe59
    go on to the focus     # jumps over the else block       ; 0x44fe5e
}
else
{
    SetWindowTextA 0x465aaf(dialog, u32[0x4a1828] text "Selling Materials")     # the title ; 0x44fe63-0x44fe6a
    i32 buyer_race = sx8(i8[0x4ed50e + sx8(i8[u32[0x57e4a0] + 0x20]) * 0x25e])     # the race of the target territory's owner (player records of 0x25e bytes; the code multiplies by 0x12f, then by 2) ; 0x44fe6f-0x44fe7e
    call 0x461e8c(address of line_text, u32[0x4a182c] text "Offering to sell some of our %s in %s to the %s.", u32[0x4a10c4 + u32[0x57e4a4] * 4] resource name, u32[0x57e49c] source territory name, u32[0x4a1068 + buyer_race * 4] race name)     # C runtime sprintf; cdecl, the caller removes 20 bytes ; 0x44fe86-0x44feb1
    SetDlgItemTextA 0x465a55(dialog, 8, address of line_text)    ; 0x44feb4-0x44febe
    SetDlgItemInt 0x465a5b(dialog, 10, 0, 0)     # the amount edit starts at 0, unsigned ; 0x44fec3-0x44feca
    SetDlgItemTextA 0x465a55(dialog, 15, u32[0x4a1830] text "Sale price offered:")     # the price edit's label ; 0x44fecf-0x44fed8
    SetDlgItemInt 0x465a5b(dialog, 11, 1, 0)     # the price per unit offered starts at 1, unsigned ; 0x44fedd-0x44fee4
    TransferMaterialsDialogTotalCostUpdate 0x44fbec(dialog)     # Total Cost: amount 0 x (price + shipping price per unit) ; 0x44fee9-0x44feea
}
SetFocus 0x465a1f(GetDlgItem 0x465a61(dialog, 10))     # the amount edit ; 0x44feef-0x44fef8
SendDlgItemMessageA 0x4659f5(dialog, 10, 0xb1 EM_SETSEL, 0, -1)     # selects the whole amount ; 0x44fefd-0x44ff09
DialogPlaceCenteredUpperThird 0x441339(dialog)     # places the dialog: centered across, a third of the way down the screen ; 0x44ff0e-0x44ff0f
frame pop ebx; mov esp, ebp; pop ebp; ret 8     # eax holds what 0x441339 left; the procedure 0x44ff1b returns 0 itself ; 0x44ff14-0x44ff18
```
