# 0x4264ef SkirineenInformationPurchaseDialogInitialize
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4264ef |
| Name | SkirineenInformationPurchaseDialogInitialize |
| Range | 0x4264ef-0x426539 74 sha256:d2b19912e244aceadf97c295f5cfa33e00fab99ce043acd5f2c44ec9581f491e |
| System | 13 |
| File | 13_interface/0x4264ef_SkirineenInformationPurchaseDialogInitialize.md |
| Status | written |
| Build order | 8 |
| Tracker | 855 |
| Rules | UI U6.1 |
| Arguments | stdcall ret 4; dialog:u32@[ebp+8] (the Skirineen Spy Report Selection dialog, template 9875) |
| Returns | none |
| Reads | 0x4a1734:ptr text "Skirineen Spy Report Selection"; 0x4a1738:ptr text "Please select the territory you want a report on. This will cost you 25 credits." (a line break after the first sentence) |
| Writes | none (the territory flags and the pick 0x4af4d4 through 0x4350f5, 0x426460 and 0x4264ae) |
| Random | none |
| Calls | 0x465aaf; 0x465a55; 0x4350f5 FlagBitsOfAllTerritoriesClear; 0x426460 SkirineenSpyReportTerritoriesMark; 0x4264ae SkirineenSpyReportFirstAllowedTerritorySelect; 0x4659a7; 0x45ed91 TerritoryPickerMapWindowMake |
| Called by | 0x426593 SkirineenInformationPurchaseDialogProcedure |
| Data | dialogs.json; strings.json#tables.string_pointers |
| Tests |  |

## What it does

Sets up the Skirineen spy report picker: it sets the title and the 25-credit prompt, clears the picked and barred marks of every territory, bars every territory but those the local player sees below level 3 (0x426460) and picks the first one left (0x4264ae). With none left it ends the dialog with -1; otherwise it makes the territory map (0x45ed91).

## How it is used

The WM_INITDIALOG step of the dialog procedure 0x426593.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                       ; 0x4264ef-0x4264f2
u32 dialog = argument 1                                      ; 0x4264f3
SetWindowTextA 0x465aaf(dialog, u32[0x4a1734] "Skirineen Spy Report Selection") ; 0x4264f6-0x4264fd
SetDlgItemTextA 0x465a55(dialog, 8, u32[0x4a1738] "Please select the territory you want a report on.\nThis will cost you 25 credits.")     # control 8, the prompt ; 0x426502-0x42650b
FlagBitsOfAllTerritoriesClear 0x4350f5(6)     # flag bits 0x2 picked and 0x4 barred ; 0x426510-0x426512
SkirineenSpyReportTerritoriesMark 0x426460()     # bars every territory but those the local player sees below level 3 ; 0x426517
if SkirineenSpyReportFirstAllowedTerritorySelect 0x4264ae() == -1     # result + 1 is 0: every territory is barred ; 0x42651c-0x426522
    EndDialog 0x4659a7(dialog, -1)                           ; 0x426524-0x42652c
else
    TerritoryPickerMapWindowMake 0x45ed91(dialog)            ; 0x42652e-0x42652f
end
frame pop ebx; pop ebp; ret 4                                ; 0x426534-0x426536
```
