# 0x45e476 SetTaxRatesDialogInitialize
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45e476 |
| Name | SetTaxRatesDialogInitialize |
| Range | 0x45e476-0x45e517 161 sha256:569be2f6d786257677e90cbefbeab84a3f61c43873a200b9819d943288e530c4 |
| System | 13 |
| File | 13_interface/0x45e476_SetTaxRatesDialogInitialize.md |
| Status | written |
| Build order | 18 |
| Tracker | 2049 |
| Rules | F37.9 |
| Arguments | stdcall ret 4; dialog:u32@[ebp+8] (window of the Set Tax Rates dialog 11000) |
| Returns | none (eax keeps 0x441339's result; the procedure 0x45e681 returns 1 itself) |
| Reads | 0x4f2444:i8 territory tax adjustment (territory records 0x4f241e + 0x6ce x number, + 0x26; records 0 to 111); 0x47fa78:ptr local player record (+ 0xb i8 colony tax level 0 to 5, + 2 i8 race); 0x478014:i32 current territory number; 0x4a18e8:ptr text "%s\nGeneral Tax Rate"; 0x4a1068:ptr race name strings (one 32-bit pointer per race) |
| Writes | 0x57f648:i32 saved tax adjustments, 112 x 32-bit, one per territory record 0 to 111 (read back by Cancel and OK in 0x45e517); 0x57f808:i32 saved colony tax level; local 128-byte text at local_0x80 (by sprintf 0x461e8c); dialog control 8 (text) and the check of radios 513 to 518 |
| Random | none |
| Calls | 0x45e30e SetTaxRatesDialogTerritoryShow; 0x461e8c; 0x465a55; 0x4659d7; 0x45e209 SetTaxRatesDialogReadoutsUpdate; 0x441339 DialogPlaceCenteredUpperThird |
| Called by | 0x45e681 SetTaxRatesDialogProcedure |
| Data | strings.json#tables.string_pointers; dialogs.json |
| Tests |  |

## What it does

Sets up the Set Tax Rates dialog: saves every territory record's tax adjustment (+ 0x26, records 0 to 111) into 0x57f648 and the local colony's tax level (player + 0xb) into 0x57f808, shows the current territory in the lower panel (0x45e30e), writes the race name and 'General Tax Rate' on two lines into control 8, checks the radio of the colony level (513 + level), fills the readouts (0x45e209) and centers the dialog in the upper third of the screen (0x441339).

## How it is used

Called by the procedure 0x45e681 for WM_INITDIALOG (0x110), which then returns 1. Draws: the routine draws no random number itself; through 0x45e209 SetTaxRatesDialogReadoutsUpdate > 0x43f4b5 ColonySummaryBuild > 0x43f3b8 ColonySummaryAddTerritory it reaches 0x42a312 (territory production) only as a forecast (second argument 0), which skips its only draw, the Art roll at 0x42a497 (0x440678 RandomBelowLimit, second generator; skipped at 0x42a47c), so that path draws no random number; 0x45e30e, 0x441339, sprintf, SetDlgItemTextA and CheckRadioButton draw none.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x80; push ebx ; 0x45e476-0x45e47c
u32 dialog = argument 1     # window of the Set Tax Rates dialog 11000 ; 0x45e47d
// local: text = the 128-byte text at local_0x80
i32 number = 0                                                  ; 0x45e480
while number < 0x70 (signed)     # tested at the end of each pass; the first pass always runs ; 0x45e498-0x45e49b
{
    i32[0x57f648 + number * 4] = sx8(i8[0x4f2444 + number * 0x6ce])     # save territory record number's tax adjustment (+ 0x26), records 0 to 111 ; 0x45e482-0x45e490
    number = number + 1                                         ; 0x45e497
}
i32[0x57f808] = sx8(i8[u32[0x47fa78] + 0xb])     # save the local colony's tax level ; 0x45e49d-0x45e4a6
SetTaxRatesDialogTerritoryShow 0x45e30e(dialog, i32[0x478014])     # the lower panel starts on the current territory ; 0x45e4ab-0x45e4b2
i32 race = sx8(i8[u32[0x47fa78] + 0x2])     # the local colony's race ; 0x45e4b7-0x45e4bc
call 0x461e8c(address of text, u32[0x4a18e8], u32[0x4a1068 + race * 4])     # sprintf (cdecl, 3 arguments removed after) with "%s\nGeneral Tax Rate" and the race's name ; 0x45e4c0-0x45e4d6
SetDlgItemTextA 0x465a55(dialog, 8, address of text)     # control 8, the heading of the colony level panel ; 0x45e4d9-0x45e4e0
i32 level = sx8(i8[u32[0x47fa78] + 0xb])     # the local colony's tax level, 0 to 5 ; 0x45e4e5-0x45e4ea
CheckRadioButton 0x4659d7(dialog, 0x201, 0x206, level + 0x201)     # radios 513 No Taxes to 518 Oppressive Taxes: check the one of the level ; 0x45e4ee-0x45e4ff
SetTaxRatesDialogReadoutsUpdate 0x45e209(dialog)                ; 0x45e504-0x45e505
DialogPlaceCenteredUpperThird 0x441339(dialog)                  ; 0x45e50a-0x45e50b
frame pop ebx; mov esp, ebp; pop ebp; ret 4     # eax keeps 0x441339's result; the procedure 0x45e681 returns 1 itself ; 0x45e510-0x45e514
```
