# 0x42777d SkirineenTechnologyDialogInitialize
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42777d |
| Name | SkirineenTechnologyDialogInitialize |
| Range | 0x42777d-0x427824 167 sha256:a9cc186437f490eb7ebc07a75faa5c84c10f98698938ae6982c4519b52737e13 |
| System | 13 |
| File | 13_interface/0x42777d_SkirineenTechnologyDialogInitialize.md |
| Status | written |
| Build order | 8 |
| Tracker | 885 |
| Rules | Formulas 14; Assets: Videos |
| Arguments | stdcall ret 4; dialog:ptr@[ebp+8] (the Skirineen technology dialog, template 10250 with procedure 0x4279cc) |
| Returns | none (eax holds what the last call left; the caller 0x4279cc returns 1 itself) |
| Reads | 0x4a1488:ptr text "Skirineen Technologies for Sale" (the dialog's title); 0x4a148c:ptr text "No Technologies Are Available" (message box title); 0x4a1490:ptr text "Lately our sources have not supplied us with any new technologies. ..." (message box text); 0x481c2c picture record of that message box (the address is used as a number); 0x4bf85c:i32 technology offer count; 0x4bf7dc:i32 offered technology number (8-byte offer entries, entry i at 0x4bf7dc + 8 x i) |
| Writes | 0x4bf860:u32 painting panel window of the Skirineen technology dialog |
| Random | none |
| Calls | 0x465aaf; 0x4273be SkirineenTechnologyOffersChooseForTurn; 0x45a5fc MessageBoxShow; 0x4659a7; 0x43b6f0 PicturePanelWindowMake; 0x42753c SkirineenTechnologyDialogListFill; 0x465a61; 0x42775a SkirineenTechnologyDialogListSelectionGet; 0x427695 SkirineenTechnologyDialogOfferDescriptionShow; 0x42a970 VideoClipPickBySpeakerAndSituation; 0x454851 AdvisorClipPlayInDialog; 0x441339 DialogPlaceCenteredUpperThird |
| Called by | 0x4279cc SkirineenTechnologyDialogProcedure |
| Data | dialogs.json; strings.json#tables.string_pointers; audio_video.json#tables.clip_picks |
| Tests |  |

## What it does

Sets up the Skirineen technology dialog: titles it, draws the turn's offer list (0x4273be) and, when nothing is offered, shows "No Technologies Are Available" and ends the dialog with 0, but goes on with the set-up all the same; it makes the painting panel (0x4bf860), fills list 6 (0x42753c), describes the selected offer (row 0 when none is selected, 0x427695), plays a Skirineen situation 7 clip in the dialog's advisor box and places the dialog in the upper third of the screen.

## How it is used

Called by the dialog's procedure 0x4279cc for WM_INITDIALOG; the dialog is opened by Purchase Technology of the black market (0x45dc91). Draw order: first the draws of 0x4273be (one per technology the local player does not know, only the first time the list is drawn in a turn), then the one draw of 0x42a970 (always called, made when the clip range is not empty); its other callees draw nothing.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi             ; 0x42777d-0x427781
ptr dialog = argument 1     # the Skirineen technology dialog (template 10250, procedure 0x4279cc) ; 0x427782
SetWindowTextA 0x465aaf(dialog, u32[0x4a1488])     # 0x4a1488 text "Skirineen Technologies for Sale" (the dialog's title) ; 0x427785-0x42778c
SkirineenTechnologyOffersChooseForTurn 0x4273be()     # draws the offer list, once per turn ; 0x427791
if i32[0x4bf85c] == 0     # 0x4bf85c technology offer count ; 0x427796-0x42779d
    MessageBoxShow 0x45a5fc(u32[0x4a148c], u32[0x4a1490], 4, 0, 0x481c2c)     # 0x4a148c title "No Technologies Are Available"; 0x4a1490 text "Lately our sources have not supplied us with any new technologies. ..."; 0x481c2c picture record ; 0x42779f-0x4277b4
    EndDialog 0x4659a7(dialog, 0)     # the dialog ends once this message returns; the steps below still run ; 0x4277b9-0x4277bc
end
u32[0x4bf860] = PicturePanelWindowMake 0x43b6f0(dialog)     # 0x4bf860 painting panel window of the Skirineen technology dialog ; 0x4277c1-0x4277c7
SkirineenTechnologyDialogListFill 0x42753c(dialog)     # fills list 6 with "<name> @ <price> credits" and selects row 0 ; 0x4277cc-0x4277cd
i32 row = SkirineenTechnologyDialogListSelectionGet 0x42775a(GetDlgItem 0x465a61(dialog, 6))     # -1 when no row is selected ; 0x4277d2-0x4277db
if row == -1                                                  ; 0x4277e0-0x4277e3
    row = 0     # no selection is read as row 0 ; 0x4277e5
end
if row == -1     # never true after the line above ; 0x4277e7-0x4277ea
    i32 technology = 0     # unreachable ; 0x4277ec-0x4277ee
else
    i32 technology = i32[0x4bf7dc + row * 8]     # 0x4bf7dc offered technology number (8-byte offer entries) ; 0x4277f0
end
SkirineenTechnologyDialogOfferDescriptionShow 0x427695(dialog, technology)     # text 8 and the painting panel ; 0x4277f7-0x4277f9
ptr clip = VideoClipPickBySpeakerAndSituation 0x42a970(7, 7, -1)     # a random Skirineen (speaker 7) clip of situation 7 ; 0x4277fe-0x427809
if clip != 0                                                  ; 0x42780b-0x42780d
    AdvisorClipPlayInDialog 0x454851(dialog, 7, clip)     # plays it in this dialog's advisor box (control 99) ; 0x42780f-0x427813
end
DialogPlaceCenteredUpperThird 0x441339(dialog)                ; 0x427818-0x427819
frame pop esi; pop ebx; pop ebp; ret 4     # eax holds what the last call left; the caller 0x4279cc returns 1 itself ; 0x42781e-0x427821
```
