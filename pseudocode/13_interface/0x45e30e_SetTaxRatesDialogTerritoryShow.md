# 0x45e30e SetTaxRatesDialogTerritoryShow
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45e30e |
| Name | SetTaxRatesDialogTerritoryShow |
| Range | 0x45e30e-0x45e476 360 sha256:3ab0204752677c984f6d7b516a0dc9539e81d06208ac5951db9a05441152703a |
| System | 13 |
| File | 13_interface/0x45e30e_SetTaxRatesDialogTerritoryShow.md |
| Status | written |
| Build order | 0 |
| Tracker | 2048 |
| Rules | F37.9 |
| Arguments | stdcall ret 8; dialog:u32@[ebp+8] (window of the Set Tax Rates dialog 11000); number:i32@[ebp+0xc] (territory number to show, 0 for none) |
| Returns | none |
| Reads | 0x4f2484:i8 seen level of a territory by player (territory records 0x4f241e + 0x6ce x number, + 0x66 + player number); 0x4dd920:u32 local player; 0x4f241e:territory records, 0x6ce bytes each (the address is used as a number: record + 0 is the territory's name text); 0x4a18e4:ptr text "Tax Adjustment for:\n%s"; 0x57f644:ptr shown territory record, read back for sprintf and its + 0x26 (i8 tax adjustment -1 to 1) |
| Writes | 0x57f644:ptr Set Tax Rates shown territory record (0 when the territory is not the local colony's); local 128-byte text buffer by sprintf 0x461e8c; dialog controls 46 (text), 17, 10 to 14 (shown or hidden) and the check of radios 10 to 12 |
| Random | none |
| Calls | 0x461e8c; 0x465a55; 0x465a61; 0x465a4f; 0x4659d7 |
| Called by | 0x45e476 SetTaxRatesDialogInitialize; 0x45e517 SetTaxRatesDialogCommand |
| Data | none |
| Tests |  |

## What it does

Shows a territory in the lower panel of Set Tax Rates. When the number is not 0 and the local player's seen level of it is 4 (its own), it becomes the shown territory (0x57f644), the heading reads "Tax Adjustment for:" and its name, control 17 is hidden, the adjustment radios 10 to 12 and readouts 13 and 14 are shown and the radio of its adjustment (+ 0x26 + 11) is checked; otherwise 0x57f644 is 0, the heading shows only the name, control 17 ("You can only tax land territories that you own.") is shown and controls 10 to 14 are hidden.

## How it is used

Called by the dialog's initialization 0x45e476 with the current territory (0x478014) and by its commands 0x45e517 after Next or Prev. found a territory; both then refresh the readouts 0x45e209.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x80; push ebx; push esi ; 0x45e30e-0x45e315
i32 number = argument 2     # territory number to show ; 0x45e316
u32 dialog = argument 1     # window of the Set Tax Rates dialog 11000 ; 0x45e319
if number != 0 and sx8(i8[0x4f2484 + number * 0x6ce + u32[0x4dd920]]) == 4     # seen level of the territory by the local player is 4: the local colony's own ; 0x45e31c-0x45e33e
{
    u32[0x57f644] = 0x4f241e + number * 0x6ce     # shown territory record ; 0x45e344-0x45e350
    call 0x461e8c(address of text, u32[0x4a18e4], u32[0x57f644])     # sprintf (cdecl) into the 128-byte text at local_0x80 with "Tax Adjustment for:\n%s" and the territory's name (record + 0) ; 0x45e355-0x45e36a
    SetDlgItemTextA 0x465a55(dialog, 0x2e, address of text)     # control 46, the panel heading ; 0x45e36d-0x45e374
    ShowWindow 0x465a4f(GetDlgItem 0x465a61(dialog, 0x11), 0)     # hide control 17 "You can only tax land territories that you own." ; 0x45e379-0x45e384
    ShowWindow 0x465a4f(GetDlgItem 0x465a61(dialog, 0xa), 5)     # show radio 10 Reduced Taxes ; 0x45e389-0x45e394
    ShowWindow 0x465a4f(GetDlgItem 0x465a61(dialog, 0xb), 5)     # show radio 11 Standard Taxes ; 0x45e399-0x45e3a4
    ShowWindow 0x465a4f(GetDlgItem 0x465a61(dialog, 0xc), 5)     # show radio 12 Increased Taxes ; 0x45e3a9-0x45e3b4
    ShowWindow 0x465a4f(GetDlgItem 0x465a61(dialog, 0xe), 5)     # show readout 14 Morale Effect ; 0x45e3b9-0x45e3c4
    ShowWindow 0x465a4f(GetDlgItem 0x465a61(dialog, 0xd), 5)     # show readout 13 Local Revenue ; 0x45e3c9-0x45e3d4
    CheckRadioButton 0x4659d7(dialog, 0xa, 0xc, sx8(i8[u32[0x57f644] + 0x26]) + 11)     # tax adjustment -1, 0, +1 checks radio 10, 11, 12 ; 0x45e3d9-0x45e3eb
    go to the frame exit     # skips the else ; 0x45e3f0
}
else
{
    u32[0x57f644] = 0     # no shown territory of the local colony ; 0x45e3f2-0x45e3f4
    ShowWindow 0x465a4f(GetDlgItem 0x465a61(dialog, 0x11), 5)     # show control 17 "You can only tax land territories that you own." ; 0x45e3f9-0x45e404
    SetDlgItemTextA 0x465a55(dialog, 0x2e, 0x4f241e + number * 0x6ce)     # control 46 shows only the territory's name (record + 0; record 0 when number is 0) ; 0x45e409-0x45e419
    ShowWindow 0x465a4f(GetDlgItem 0x465a61(dialog, 0xa), 0)     # hide radio 10 ; 0x45e41e-0x45e429
    ShowWindow 0x465a4f(GetDlgItem 0x465a61(dialog, 0xb), 0)     # hide radio 11 ; 0x45e42e-0x45e439
    ShowWindow 0x465a4f(GetDlgItem 0x465a61(dialog, 0xc), 0)     # hide radio 12 ; 0x45e43e-0x45e449
    ShowWindow 0x465a4f(GetDlgItem 0x465a61(dialog, 0xe), 0)     # hide readout 14 ; 0x45e44e-0x45e459
    ShowWindow 0x465a4f(GetDlgItem 0x465a61(dialog, 0xd), 0)     # hide readout 13 ; 0x45e45e-0x45e469
}
frame pop esi; pop ebx; mov esp, ebp; pop ebp; ret 8              ; 0x45e46e-0x45e473
```
