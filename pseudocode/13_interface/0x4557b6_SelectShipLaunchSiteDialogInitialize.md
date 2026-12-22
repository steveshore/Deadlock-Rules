# 0x4557b6 SelectShipLaunchSiteDialogInitialize
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4557b6 |
| Name | SelectShipLaunchSiteDialogInitialize |
| Range | 0x4557b6-0x455811 91 sha256:e72e1188c29c0180bf05198851e48ba367200c4ece83829f69d9a8adeda5c143 |
| System | 13 |
| File | 13_interface/0x4557b6_SelectShipLaunchSiteDialogInitialize.md |
| Status | written |
| Build order | 8 |
| Tracker | 1894 |
| Rules | B15 |
| Arguments | stdcall ret 8; dialog:ptr@[ebp+8] (the Select Ship Launch Site window, template 9875); territory_number:i32@[ebp+0xc] (the WM_INITDIALOG parameter: the Shipyard's or Hydroport's territory, building + 8 16-bit value sign-extended by the opener 0x457318 at 0x457815) |
| Returns | none (eax as 0x45ed91 left it; the dialog procedure 0x455879 returns 1 itself) |
| Reads | 0x4a18ec:ptr text "Select Ship Launch Site" (dialog title); 0x4a18f0:ptr text "Please select where to launch your ships." (control 8); 0x4f241e:territory records (0x6ce bytes each; the address is used as a number) |
| Writes | 0x57e9c4:ptr territory record of the Select Ship Launch Site dialog (through the callees: territory + 0x1c flag bits 0x4 and 0x2 of every territory, 0x4af4d4 picked territory, 0x57f810 map cell size, 0x57f814 map window) |
| Random | none |
| Calls | 0x465aaf; 0x465a55; 0x4350f5 FlagBitsOfAllTerritoriesClear; 0x4556e8 LaunchOceanChoicesMark; 0x45577f LaunchOceanFirstAllowedTerritorySelect; 0x4659a7; 0x45ed91 TerritoryPickerMapWindowMake |
| Called by | 0x455879 SelectShipLaunchSiteDialogProcedure |
| Data | dialogs.json; strings.json |
| Tests |  |

## What it does

Starts the Select Ship Launch Site dialog (spec B15): keeps the port's territory record in 0x57e9c4, sets the title and the prompt (control 8), clears flag bits 0x4 and 0x2 of every territory, bars all but the offered ocean neighbors (0x4556e8), picks the first offered one (0x45577f) and makes the map window (0x45ed91). It ends the dialog with -1 only when the first offered territory is number 0; with none offered (-1) the dialog stays open.

## How it is used

Run by the launch ocean picker's procedure 0x455879 on WM_INITDIALOG; the dialog's other parts are 0x455811 SelectShipLaunchSiteDialogMapClick and the commands 0x455826 SelectShipLaunchSiteDialogCommand. No draw, here or in the callees.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                       ; 0x4557b6-0x4557b9
ptr dialog = argument 1     # the Select Ship Launch Site window (template 9875) ; 0x4557ba
ptr territory = 0x4f241e + i32 argument 2 * 0x6ce     # argument 2: the port's territory number; territory record (0x6ce bytes each), product signed, lower 32 bits kept ; 0x4557bd-0x4557c4
u32[0x57e9c4] launch_site_territory = territory     # the territory whose ocean neighbors are offered ; 0x4557ca
SetWindowTextA 0x465aaf(dialog, u32[0x4a18ec] launch_site_title_text)     # "Select Ship Launch Site" ; 0x4557cf-0x4557d6
SetDlgItemTextA 0x465a55(dialog, 8, u32[0x4a18f0] launch_site_prompt_text)     # control 8: "Please select where to launch your ships." ; 0x4557db-0x4557e4
FlagBitsOfAllTerritoriesClear 0x4350f5(6)     # clears bits 0x4 (barred) and 0x2 (picked) of + 0x1c in every territory ; 0x4557e9-0x4557eb
LaunchOceanChoicesMark 0x4556e8()     # bars every territory but the offered ocean neighbors ; 0x4557f0
i32 first_choice = LaunchOceanFirstAllowedTerritorySelect 0x45577f()     # the first offered territory's number (picked, into 0x4af4d4), or -1 when none ; 0x4557f5
if first_choice == 0     # only a first choice of territory number 0 closes the dialog; -1 (none offered) does not ; 0x4557fa-0x4557fc
    EndDialog 0x4659a7(dialog, -1)     # the dialog ends as if canceled, but this routine goes on ; 0x4557fe-0x455801
end
TerritoryPickerMapWindowMake 0x45ed91(dialog)     # makes and draws the map window, places the dialog ; 0x455806-0x455807
frame pop ebx; pop ebp; ret 8                                ; 0x45580c-0x45580e
```
