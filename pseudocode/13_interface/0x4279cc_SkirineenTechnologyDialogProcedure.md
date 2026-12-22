# 0x4279cc SkirineenTechnologyDialogProcedure
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4279cc |
| Name | SkirineenTechnologyDialogProcedure |
| Range | 0x4279cc-0x427a31 101 sha256:f3c91f4db648c2050e8611eb8c57f8b64448d313747cbb0b633c339ab0e48b71 |
| System | 13 |
| File | 13_interface/0x4279cc_SkirineenTechnologyDialogProcedure.md |
| Status | written |
| Build order | 25 |
| Tracker | 887 |
| Rules | UI U6.3 + .425031 |
| Arguments | stdcall ret 0x10; dialog:u32@[ebp+8] (window of the Skirineen technology dialog, template 10250); message:u32@[ebp+0xc] (window message, all 32 bits compared); word_parameter:u32@[ebp+0x10] (WM_COMMAND: the command value; WM_CTLCOLORSTATIC: the device context); long_parameter:u32@[ebp+0x14] (WM_CTLCOLORSTATIC: the control window; not read otherwise) |
| Returns | i32@eax 1 for WM_ERASEBKGND, WM_INITDIALOG and WM_COMMAND; the brush of 0x43b177 for WM_CTLCOLORSTATIC; 0 for every other message |
| Reads | 0x4dd8e0:u32 background tile bitmap (passed to 0x43b177) |
| Writes | none |
| Random | none |
| Calls | 0x42777d SkirineenTechnologyDialogInitialize; 0x43b1e0 DialogBackgroundErase; 0x43b177 DialogLabelBackgroundBrushChoose; 0x427824 SkirineenTechnologyDialogCommand |
| Called by | ptr in 0x45dc91; export @BlackTechDialog$qpvuiuil |
| Data | dialogs.json#dialogs.10250 |
| Tests |  |

## What it does

The dialog procedure of the black market's technology list (template 10250): WM_ERASEBKGND tiles the background (0x43b1e0), WM_INITDIALOG goes to 0x42777d and WM_COMMAND to 0x427824, each returning 1, and WM_CTLCOLORSTATIC returns the label brush of 0x43b177 with the tile bitmap 0x4dd8e0; every other message returns 0.

## How it is used

Passed to DialogBoxParamA by 0x45dc91 SkirineenTechnologyDialogOpen (template 10250, lParam 0, the black market dialog as parent), which Purchase Technology (control 12) of 0x45dd65 runs; the same template serves Assign Research Project with 0x45b091. Draw order (all through callees): on WM_INITDIALOG the draws of 0x4273be at 0x427412 (one per technology the local player does not know, only the first time the list is drawn in a turn), then one draw of 0x42a970 at 0x42a9e8 (made when the clip range is not empty); on WM_COMMAND the draws of 0x427824: Advice makes, after the help dialog closes, one draw of 0x42a970 (the help dialog itself draws only for an entry whose clip number is 1353, 0x43b4d7), and a completed Buy sends and applies command 43 (0x4462e1 > 0x4275ed), which opens the technology's help entry and may open the research dialog (procedure 0x45b091: its initialization 0x45ac91 picks a situation 17 clip with 0x42a970 and its commands 0x45af0f may draw); the background and the brush draw nothing. The network send 0x446945 draws nothing here: it applies received commands only while it waits for a computer player (0x446989), never for the local player.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x4279cc-0x4279cd
u32 message = argument 2     # the window message (all 32 bits are read) ; 0x4279cf
# the message is matched by subtractions in turn: 0x14, 0xfc (0x110), 1 (0x111), 0x27 (0x138)
if message - 0x14 == 0     # WM_ERASEBKGND                       ; 0x4279d2-0x4279d5
{
    DialogBackgroundErase 0x43b1e0(argument 1 dialog)     # tiles the background ; 0x4279f7-0x4279fa
    return 1                                                     ; 0x4279ff-0x427a04
}
else if message - 0x14 - 0xfc == 0     # 0x110 WM_INITDIALOG      ; 0x4279d7-0x4279dc
{
    SkirineenTechnologyDialogInitialize 0x42777d(argument 1 dialog)     # the turn's offers, the list, the description and a Skirineen situation 7 clip ; 0x4279e8-0x4279eb
    return 1     # Windows gives the focus to the first tab stop    ; 0x4279f0-0x4279f5
}
else if message - 0x14 - 0xfc - 1 == 0     # 0x111 WM_COMMAND     ; 0x4279de-0x4279df
{
    SkirineenTechnologyDialogCommand 0x427824(argument 1 dialog, argument 3 command_word)     # Buy, Cancel, Advice, the offer list ; 0x427a19-0x427a1f
    return 1                                                     ; 0x427a24-0x427a29
}
else if message - 0x14 - 0xfc - 1 - 0x27 == 0     # 0x138 WM_CTLCOLORSTATIC ; 0x4279e1-0x4279e4
{
    # tile the label and give its brush; argument 3 is the device context, argument 4 the control window
    return DialogLabelBackgroundBrushChoose 0x43b177(argument 3 device_context, argument 4 control, u32[0x4dd8e0] background_tile_bitmap) ; 0x427a06-0x427a12, 0x427a17
}
return 0     # every other message                               ; 0x4279e6, 0x427a2b
frame pop ebp; ret 0x10     # the result is in eax                ; 0x427a2d-0x427a2e
```
