# 0x45e209 SetTaxRatesDialogReadoutsUpdate
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45e209 |
| Name | SetTaxRatesDialogReadoutsUpdate |
| Range | 0x45e209-0x45e30e 261 sha256:95531d93b861be91594b132937e62968139031bc0605bce035f378b0f90773da |
| System | 13 |
| File | 13_interface/0x45e209_SetTaxRatesDialogReadoutsUpdate.md |
| Status | written |
| Build order | 17 |
| Tracker | 2047 |
| Rules | F37.9 + F7.1; Formulas 6 |
| Arguments | stdcall ret 4; dialog:u32@[ebp+8] (window of the Set Tax Rates dialog 11000) |
| Returns | none (eax keeps the last SetDlgItemTextA result, which no caller uses) |
| Reads | 0x57f644:ptr Set Tax Rates shown territory record (0 when the lower panel shows no territory of the local colony); 0x47fa78:ptr local player record (+ 0xb i8 colony tax level 0 to 5); 0x4dd920:u32 local player; 0x4a18d8:ptr text "Local Revenue\n%s Cr."; 0x4a18dc:ptr text "Morale Effect\n%d"; 0x4a18e0:ptr text "Total Revenue\n%s Cr."; 0x47f934:i32 morale by tax level (6 x 32-bit: 10, 5, 0, -2, -5, -10); summary+0xc:i32 tax income (local colony summary at local_0x108) |
| Writes | local 0x78-byte colony summary at local_0x108 (filled by 0x43f4b5, which also writes player + 0x3c and, through 0x43f3b8, each counted territory's + 0x670 wanted levels and + 0x69c forecast); local 16-byte number text at local_0x90 (by 0x441405); local 128-byte text at local_0x80 (by sprintf 0x461e8c); dialog controls 13 and 14 (only when a territory is shown), 15 and 16 (texts) |
| Random | none |
| Calls | 0x43f5dc TaxOfTerritory; 0x441405 NumberToTextWithThousandsCommas; 0x461e8c; 0x465a55; 0x43f579 TaxLevelOfTerritory; 0x43f4b5 ColonySummaryBuild |
| Called by | 0x45e476 SetTaxRatesDialogInitialize; 0x45e517 SetTaxRatesDialogCommand |
| Data | formula_tables.json#tables.tax_morale; strings.json#tables.string_pointers; dialogs.json |
| Tests |  |

## What it does

Fills the readouts of Set Tax Rates: when a territory of the local colony is shown (0x57f644), control 13 Local Revenue (its tax this turn, 0x43f5dc, with thousands commas) and control 14 its Morale Effect (table 0x47f934 at its tax level, 0x43f579); then always control 15 Total Revenue (the tax income + 0xc of the local colony's summary, 0x43f4b5) and control 16 the Morale Effect of the colony level (table 0x47f934 at player + 0xb). The morale numbers are written with %d, so a positive effect has no plus sign.

## How it is used

Called once by the initialization 0x45e476 and by the commands 0x45e517 after each change: a colony level radio 513 to 518 (0x45e621, after player + 0xb = id - 513), an adjustment radio 10 to 12 (0x45e638, after the shown territory's + 0x26 = id - 11), Next (0x45e657, after 0x45e154 found a territory and 0x45e30e showed it) and Prev. (0x45e676, after 0x45e1b0 and 0x45e30e). Every call rebuilds the local colony's summary, so it recomputes each counted territory's forecast and wanted levels and rewrites player + 0x3c. Draws: the routine draws no random number itself; it reaches 0x42a312 (territory production) only as a forecast (second argument 0) through 0x43f4b5 ColonySummaryBuild > 0x43f3b8 ColonySummaryAddTerritory, which skips its only draw, the Art roll at 0x42a497 (0x440678 RandomBelowLimit, second generator; skipped at 0x42a47c), so that path draws no random number; its other callees (0x43f5dc, 0x43f579, 0x441405, sprintf, SetDlgItemTextA) draw none.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x108; push ebx; push esi ; 0x45e209-0x45e213
u32 dialog = argument 1     # window of the Set Tax Rates dialog 11000 ; 0x45e214
// locals: summary = the 0x78-byte colony summary at local_0x108; number_text = the 16-byte text at local_0x90; text = the 128-byte text at local_0x80
if u32[0x57f644] != 0     # a territory of the local colony is shown in the lower panel ; 0x45e217-0x45e21e
{
    i32 local_revenue = TaxOfTerritory 0x43f5dc(u32[0x47fa78], u32[0x57f644])     # local player record, shown territory record ; 0x45e220-0x45e22c
    ptr number = NumberToTextWithThousandsCommas 0x441405(local_revenue, address of number_text)     # returns the address of number_text ; 0x45e231-0x45e23b
    call 0x461e8c(address of text, u32[0x4a18d8], number)     # sprintf (cdecl, 3 arguments removed after) with "Local Revenue\n%s Cr." ; 0x45e240-0x45e250
    SetDlgItemTextA 0x465a55(dialog, 0xd, address of text)     # readout 13 Local Revenue ; 0x45e253-0x45e25a
    i32 level = TaxLevelOfTerritory 0x43f579(u32[0x47fa78], u32[0x57f644])     # the territory's tax level 0 to 5 (owner's colony level + its adjustment, held within 0 to 5) ; 0x45e25f-0x45e26b
    call 0x461e8c(address of text, u32[0x4a18dc], i32[0x47f934 + level * 4])     # sprintf with "Morale Effect\n%d" and the morale by tax level (10, 5, 0, -2, -5, -10) ; 0x45e270-0x45e286
    SetDlgItemTextA 0x465a55(dialog, 0xe, address of text)     # readout 14 Morale Effect of the territory ; 0x45e289-0x45e290
}
ColonySummaryBuild 0x43f4b5(address of summary, u32[0x4dd920])     # colony summary of the local player ; 0x45e295-0x45e2a2
number = NumberToTextWithThousandsCommas 0x441405(i32[summary + 0xc], address of number_text)     # summary + 0xc: tax income of the territories counted ; 0x45e2a7-0x45e2b4
call 0x461e8c(address of text, u32[0x4a18e0], number)     # sprintf with "Total Revenue\n%s Cr." ; 0x45e2b9-0x45e2c9
SetDlgItemTextA 0x465a55(dialog, 0xf, address of text)     # readout 15 Total Revenue ; 0x45e2cc-0x45e2d3
i32 colony_level = sx8(i8[u32[0x47fa78] + 0xb])     # the local colony's tax level, 0 to 5 ; 0x45e2d8-0x45e2dd
call 0x461e8c(address of text, u32[0x4a18dc], i32[0x47f934 + colony_level * 4])     # sprintf with "Morale Effect\n%d" and the morale of the colony level ; 0x45e2e1-0x45e2f7
SetDlgItemTextA 0x465a55(dialog, 0x10, address of text)     # readout 16 Morale Effect of the colony level ; 0x45e2fa-0x45e301
frame pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4     # eax keeps SetDlgItemTextA's result ; 0x45e306-0x45e30b
```
