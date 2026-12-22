# 0x45df90 SkirineenMarketDialogProcedure
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45df90 |
| Name | SkirineenMarketDialogProcedure |
| Range | 0x45df90-0x45dff8 104 sha256:520b8f29dabadd48ee102d3dd3f78423c675a2383dfaa9a1a1d28063e74fc390 |
| System | 13 |
| File | 13_interface/0x45df90_SkirineenMarketDialogProcedure.md |
| Status | written |
| Build order | 26 |
| Tracker | 2042 |
| Rules | UI U6.3 + Black market |
| Arguments | stdcall ret 0x10; dialog:u32@[ebp+8] (window of the black market dialog 13000 Choose Your Poison); message:u32@[ebp+0xc] (window message, all 32 bits compared); word_parameter:u32@[ebp+0x10] (WM_COMMAND: the command value; WM_CTLCOLORSTATIC: the device context); long_parameter:u32@[ebp+0x14] (WM_INITDIALOG: 1 when the market opened by itself, 0 when the player opened it; WM_CTLCOLORSTATIC: the control window) |
| Returns | i32@eax 1 for WM_ERASEBKGND, WM_INITDIALOG and WM_COMMAND; the brush of 0x43b177 for WM_CTLCOLORSTATIC; 0 for every other message |
| Reads | 0x4dd8e0:u32 background tile bitmap (passed to 0x43b177) |
| Writes | none |
| Random | none |
| Calls | 0x45dec3 SkirineenMarketDialogInitialize; 0x43b1e0 DialogBackgroundErase; 0x43b177 DialogLabelBackgroundBrushChoose; 0x45dd65 SkirineenMarketDialogCommand |
| Called by | ptr in 0x42b445; ptr in 0x4359ac; export @SkirineenDialog$qpvuiuil |
| Data | dialogs.json#dialogs.13000 |
| Tests |  |

## What it does

The dialog procedure of the black market dialog 13000 Choose Your Poison: WM_ERASEBKGND tiles the background (0x43b1e0), WM_INITDIALOG goes to 0x45dec3 with the lParam (1 when the market opened by itself, 0 when the player opened it) and WM_COMMAND to 0x45dd65, each returning 1, and WM_CTLCOLORSTATIC returns the label brush of 0x43b177; every other message returns 0.

## How it is used

Passed to DialogBoxParamA (template 13000, the main window as parent) by 0x42b445 SkirineenVisitCheckAndSchedule when the market opens by itself (lParam 1, at 0x42b482) and by 0x4359ac SkirineenMarketOpenByPlayer for the black market command (lParam 0, at 0x4359d3). Draw order (all through callees): on WM_INITDIALOG 0x45dec3 makes one draw in 0x42a970 at 0x42a9e8 (when the Skirineen range of the situation is not empty), then one in 0x42b445(1) at 0x42b4e0; on WM_COMMAND 0x45dd65 makes, for a Purchase button, first the draws of the purchase dialog it opens (0x426b88, 0x427f24, 0x4279cc, or 0x45dcb2's picker and purchase), then one 0x42a970 draw for the situation 0 clip, and for Advice the help dialog's draws (only for an entry whose clip number is 1353, 0x43b4d7) and then one 0x42a970 draw for situation 3; Done, the background and the brush draw nothing. A clip that plays draws later in the advisor window's idle loop 0x4539a6, not in these calls.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x45df90-0x45df91
u32 message = argument 2     # the window message (all 32 bits are read) ; 0x45df93
# the message is matched by subtractions in turn: 0x14, 0xfc (0x110), 1 (0x111), 0x27 (0x138)
if message - 0x14 == 0     # WM_ERASEBKGND                       ; 0x45df96-0x45df99
{
    DialogBackgroundErase 0x43b1e0(argument 1 dialog)     # tiles the background ; 0x45dfbe-0x45dfc1
    return 1                                                     ; 0x45dfc6-0x45dfcb
}
else if message - 0x14 - 0xfc == 0     # 0x110 WM_INITDIALOG      ; 0x45df9b-0x45dfa0
{
    # argument 4 is the lParam of DialogBoxParamA: 1 when the market opens by itself (0x42b445), 0 when the player opens it (0x4359ac)
    SkirineenMarketDialogInitialize 0x45dec3(argument 1 dialog, argument 4 opened_by_itself)     # greeting clip, the version test of buttons 12 and 13, the next-visit turn ; 0x45dfac-0x45dfb2
    return 1     # Windows gives the focus to the first tab stop    ; 0x45dfb7-0x45dfbc
}
else if message - 0x14 - 0xfc - 1 == 0     # 0x111 WM_COMMAND     ; 0x45dfa2-0x45dfa3
{
    SkirineenMarketDialogCommand 0x45dd65(argument 1 dialog, argument 3 command_word)     # Done, Advice and the four Purchase buttons ; 0x45dfe0-0x45dfe6
    return 1                                                     ; 0x45dfeb-0x45dff0
}
else if message - 0x14 - 0xfc - 1 - 0x27 == 0     # 0x138 WM_CTLCOLORSTATIC ; 0x45dfa5-0x45dfa8
{
    # tile the label and give its brush; argument 3 is the device context, argument 4 the control window
    return DialogLabelBackgroundBrushChoose 0x43b177(argument 3 device_context, argument 4 control, u32[0x4dd8e0] background_tile_bitmap) ; 0x45dfcd-0x45dfd9, 0x45dfde
}
return 0     # every other message                               ; 0x45dfaa, 0x45dff2
frame pop ebp; ret 0x10     # the result is in eax                ; 0x45dff4-0x45dff5
```
