# 0x43b1b7 DialogButtonBackgroundBrushChoose
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43b1b7 |
| Name | DialogButtonBackgroundBrushChoose |
| Range | 0x43b1b7-0x43b1e0 41 sha256:3d9b3ceadc0d29296ca3a3e0833d190f2936761a360028cb701c2b6fecbda6f8 |
| System | 13 |
| File | 13_interface/0x43b1b7_DialogButtonBackgroundBrushChoose.md |
| Status | written |
| Build order | 0 |
| Tracker | 1266 |
| Rules | UI U2.3 |
| Arguments | stdcall ret 8; device_context:ptr@[ebp+8] (the button's device context, wParam of WM_CTLCOLORBTN); button_window:ptr@[ebp+0xc] (the button control, lParam) |
| Returns | ptr@eax the pattern brush 0x4dd8e8 for a control id above 9 (signed); 0 for any other, so Windows uses its default colors |
| Reads | 0x4dd8e8:ptr brush made with bitmap 55 (8 x 8 pattern) |
| Writes | none (the device context's background mode, set to transparent for an id above 9) |
| Random | none |
| Calls | 0x465935; 0x465b03 |
| Called by | 0x433420 GameOptionsViewDialogProcedure; 0x4372a5 MessageViewingOptionsDialogProcedure; 0x43d678 SetupPlanetTypeDialogProcedure; 0x447db0 BuildUnitDialogProcedure; 0x457aaa BuildingProductionDialogProcedure; 0x458d61 StatisticsDialogProcedure; 0x459008 SetupCustomDifficultyDialogProcedure; 0x459805 SetupGameOptionsDialogProcedure; 0x459ce7 SetupModemConfigurationDialogProcedure; 0x459d68 SetupJoinNetworkGameDialogProcedure; 0x45b0fc SetupMultiPlayerDialogProcedure; 0x45bbe9 RaceDialogProcedure; 0x45c497 SelectBuildingDialogProcedure; 0x45d1d0 SendMessageDialogProcedure; 0x45d73c PersonalSettingsDialogProcedure; 0x45db21 GlobalProductionDialogProcedure; 0x45e681 SetTaxRatesDialogProcedure; 0x45ec40 WorldCreationDialogProcedure |
| Data | none |
| Tests |  |

## What it does

Answers a dialog's WM_CTLCOLORBTN: for a button whose control id is above 9 (check and radio boxes) it sets transparent text and returns the 8 x 8 pattern brush of bitmap 55; for ids up to 9 it returns 0. On Windows 11 the check and radio boxes do not come here: Windows sends WM_CTLCOLORSTATIC for them, which 0x43b177 answers (UI doc U6, Dialog backgrounds and frames).

## Pseudocode

```
frame push ebp; mov ebp, esp                                 ; 0x43b1b7-0x43b1b8
if GetWindowLongA 0x465935(argument 2, -12) > 9 (signed)     # argument 2 the button's window; -12 GWL_ID, its control id ; 0x43b1ba-0x43b1c7
    SetBkMode 0x465b03(argument 1, 1)     # argument 1 the button's device context; 1 TRANSPARENT ; 0x43b1c9-0x43b1ce
    return u32[0x4dd8e8]     # 0x4dd8e8 brush made with bitmap 55; jumps to the frame exit ; 0x43b1d3-0x43b1d8
end
return 0     # Windows' default colors                       ; 0x43b1da
frame pop ebp; ret 8                                         ; 0x43b1dc-0x43b1dd
```
