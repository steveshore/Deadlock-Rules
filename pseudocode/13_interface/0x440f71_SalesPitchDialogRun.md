# 0x440f71 SalesPitchDialogRun
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x440f71 |
| Name | SalesPitchDialogRun |
| Range | 0x440f71-0x440fac 59 sha256:641c5712723475216ec24c83c0ba2c941ea167b10a956b53f24f09b86500ba1c |
| System | 13 |
| File | 13_interface/0x440f71_SalesPitchDialogRun.md |
| Status | written |
| Build order | 0 |
| Tracker | 1385;161 |
| Rules | UI U6.2; UI U1.1 |
| Arguments | stdcall ret 4; at_program_exit:i32@[ebp+8] (0 at startup, 1 at program exit; passed to the dialog) |
| Returns | none (no caller reads eax) |
| Reads | 0x479338:u32 version limits routine (0x42fdf4 in the full version); 0x47fa74:u32 Mplayer check program started (set at 0x45b329); 0x4dd8bc:u32 program handle; 0x4dd8c4:u32 main window |
| Writes | none |
| Random | none |
| Calls | 0x465ab5 |
| Called by | 0x441073 ProgramExitCleanUpAndQuit; 0x442dd1 MainRoutineAndTurnLoop |
| Data | dialogs.json |
| Tests |  |

## What it does

Shows the Deadlock Sales Pitch (dialog 18400), only in the limited version and only while 0x47fa74 is 0. It never shows in this release, because 0x440730 always selects the full version.

## Pseudocode

```
frame push ebp; mov ebp, esp ; 0x440f71-0x440f72
if u32[0x479338] version_limits_routine != 0x42fdf4     # the limited version; never true in this release ; 0x440f74-0x440f7f
    if u32[0x47fa74] mplayer_check_started == 0 ; 0x440f81-0x440f88
        DialogBoxParamA 0x465ab5(u32[0x4dd8bc] program_handle, 0x47e0, u32[0x4dd8c4] main_window, 0x440e56, argument 1)     # dialog 18400 Deadlock Sales Pitch, procedure SalesPitchDialogProcedure 0x440e56; modal; the result is not read ; 0x440f8a-0x440fa3
    end
end
frame pop ebp; ret 4 ; 0x440fa8-0x440fa9
```
