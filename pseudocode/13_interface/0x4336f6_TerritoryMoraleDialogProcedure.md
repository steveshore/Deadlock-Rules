# 0x4336f6 TerritoryMoraleDialogProcedure
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4336f6 |
| Name | TerritoryMoraleDialogProcedure |
| Range | 0x4336f6-0x433884 398 sha256:ff56be302139722af538eeb4f67022a57994b30df2f259c43cccd179d589ba5d |
| System | 13 |
| File | 13_interface/0x4336f6_TerritoryMoraleDialogProcedure.md |
| Status | written |
| Build order | 17 |
| Tracker | 1096 |
| Rules | F37.9 + F37.12; F37.3; P11 |
| Arguments | stdcall ret 0x10; dialog:ptr@[ebp+8] (window handle of dialog 18300 Territory Morale); message:u32@[ebp+0xc] (window message); wParam:u32@[ebp+0x10] (WM_COMMAND: low 16 bits the control id, the whole value is passed to EndDialog; WM_CTLCOLORSTATIC: the device context); lParam:u32@[ebp+0x14] (WM_INITDIALOG: the territory record, the DialogBoxParamA parameter of 0x433884; WM_CTLCOLORSTATIC: the control window; WM_DRAWITEM: pointer to the DRAWITEMSTRUCT) |
| Returns | i32@eax 1 for WM_INITDIALOG (Windows gives the focus to the first control), WM_COMMAND (any control) and WM_ERASEBKGND; the brush from 0x43b177 for WM_CTLCOLORSTATIC; 0 for WM_DRAWITEM (after drawing) and every other message |
| Reads | 0x4dd920:u32 local player number; 0x4a1604:ptr text 'Morale in %s'; 0x4a1608:ptr text 'Culture at Maximum'; 0x47a7f0:text format '%d%%\n%d%%\n\n\n%+d\n%+d\n%+d\n%+d\n%+d\n' (address passed); 0x499c20:u32 tutorial runs; 0x4dd89c:i32 morale component 1 overpopulation O; 0x4dd8a0:i32 morale component 2 food F; 0x4dd8a4:i32 morale component 3 minus the patrol count P; 0x4dd8a8:i32 morale component 4 tax T; 0x4dd8ac:i32 morale component 5 suppression S; 0x4dd8b0:i32 morale component 6 culture C (0 to 25); 0x4dd8b4:i32 morale component 7 art A (the components as MoraleForecastOfTerritory 0x43fd2c has just left them); 0x4dd8e0:u32 background tile bitmap (128 x 64); 0x481b7c:address frame record of group 014 frame 10 drawn in owner-drawn control 7 (the address is used as a number); territory+0x0:text name (26 bytes, passed to sprintf); territory+0x27:i8 current morale; lParam+0x14:u32 DRAWITEMSTRUCT control window; lParam+0x18:u32 DRAWITEMSTRUCT device context |
| Writes | 0x499c30:u32 tutorial step action done (1, in the tutorial only); summary (0x78-byte local at ebp-0x178, filled by 0x43f4b5 and never read); text (256-byte local at ebp-0x100); the dialog's title, text 8 and text 10 |
| Random | none |
| Calls | 0x43f4b5 ColonySummaryBuild; 0x43fd2c MoraleForecastOfTerritory; 0x461e8c; 0x465aaf; 0x465a55; 0x441339 DialogPlaceCenteredUpperThird; 0x4659a7; 0x43b9d9 HelpDialogOpenAtEntry; 0x43b1e0 DialogBackgroundErase; 0x43b177 DialogLabelBackgroundBrushChoose; 0x43acea PaintingDrawInOwnerDrawnControl |
| Called by | ptr in 0x433884; export @MoraleDialog$qpvuiuil |
| Data | dialogs.json; strings.json#tables.string_pointers; strings.json#tables.code_literals; strings.json#tables.help_tree; sprite_groups.json#group_014_frames |
| Tests |  |

## What it does

The dialog procedure of dialog 18300 Territory Morale (spec F37.9): on WM_INITDIALOG it builds the local colony's summary (0x43f4b5, not read), forecasts the territory's morale (0x43fd2c), sets the title 'Morale in <territory>', writes into text 8 the current morale and the forecast as 'N%', two empty lines, then the signed components Over population (O), Starvation (F), Taxation (T), Military Presence (S - P) and Culture and Art (C + A), puts 'Culture at Maximum' in text 10 when the culture component is 25 or more, sets the tutorial flag 0x499c30 in the tutorial and places the dialog a third down the screen; it tiles the background and labels, draws group 014 frame 10 in control 7, ends the dialog with the whole wParam for OK (1) or the close box and Esc (2), and opens the help at Colony Upkeep: Morale for Advice (9).

## How it is used

Run only by TerritoryMoraleDialogOpen 0x433884 through DialogBoxParamA, with the current territory's record as the parameter. Draw order: it draws nothing itself; on WM_INITDIALOG, ColonySummaryBuild 0x43f4b5 reaches the territory production 0x42a312 only as a forecast (second argument 0) through 0x43f3b8 ColonySummaryAddTerritory for each territory the local colony owns, which skips its only draw, the Art roll at 0x42a497 (0x440678 RandomBelowLimit, second generator; skipped at 0x42a47c), so that path draws no random number; 0x43fd2c, 0x441339, 0x43b1e0, 0x43b177 and 0x43acea draw none; Advice opens the help at the Morale entry (clip 1371, no draw), and only moving on inside the help to an entry with clip 1353 (the root, the Help Button entry) draws the first generator once in 0x42a970 (0x42a9e8) through 0x43b4d7.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, 0xfffffe88; push ebx; push esi     # 0x178 bytes of locals: summary (0x78 bytes at ebp - 0x178), text (256 bytes at ebp - 0x100) ; 0x4336f6-0x433700
u32 message = argument 2                                     ; 0x433701
# the message is matched by compares and subtractions: 0x110, 0x14, 0x2b, 0x111, 0x138
if message > 0x110 (signed), go to above_init_dialog         ; 0x433704-0x433709
if message == 0x110, go to init_dialog     # WM_INITDIALOG   ; 0x43370b
if message - 0x14 == 0, go to erase_background     # WM_ERASEBKGND ; 0x43370d-0x433710
if message - 0x14 - 0x17 == 0, go to draw_item     # 0x2b WM_DRAWITEM ; 0x433716-0x433719
go to not_handled                                            ; 0x43371f
above_init_dialog: if message - 0x111 == 0, go to command     # WM_COMMAND ; 0x433724-0x433729
if message - 0x111 - 0x27 == 0, go to static_color     # 0x138 WM_CTLCOLORSTATIC ; 0x43372f-0x433732
go to not_handled                                            ; 0x433738

# WM_INITDIALOG: argument 4 is the territory record that TerritoryMoraleDialogOpen 0x433884 passed to DialogBoxParamA
init_dialog: ptr territory = argument 4                      ; 0x43373d
ColonySummaryBuild 0x43f4b5(address of summary, u32[0x4dd920] local_player)     # the summary is never read here ; 0x433740-0x43374d
i32 forecast = MoraleForecastOfTerritory 0x43fd2c(territory)     # next turn's morale, 0 to 100; it also leaves the morale components in 0x4dd898-0x4dd8bc ; 0x433752-0x433758
call 0x461e8c(address of text, u32[0x4a1604] "Morale in %s", territory)     # C runtime sprintf; the territory's name text is at + 0; the caller removes the 12 bytes ; 0x43375a-0x43376d
SetWindowTextA 0x465aaf(argument 1 dialog, address of text)     # the title "Morale in <territory>" ; 0x433770-0x43377a
if u32[0x499c20] tutorial_runs != 0                         ; 0x43377f-0x433786
{
    u32[0x499c30] tutorial_step_action_done = 1              ; 0x433788
}
i32 culture_and_art = i32[0x4dd8b0] culture_component + i32[0x4dd8b4] art_component     # components 6 and 7 ; 0x433792-0x43379d
i32 military_presence = i32[0x4dd8a4] minus_patrol_count + i32[0x4dd8ac] suppression_component     # components 3 and 5: S - P ; 0x43379e-0x4337a9
call 0x461e8c(address of text, 0x47a7f0 "%d%%\n%d%%\n\n\n%+d\n%+d\n%+d\n%+d\n%+d\n", sx8(i8[territory + 0x27]) current_morale, forecast, i32[0x4dd89c] overpopulation_component, i32[0x4dd8a0] food_component, i32[0x4dd8a8] tax_component, military_presence, culture_and_art)     # C runtime sprintf; the caller removes the 36 bytes; lines: current %, forecast %, two empty lines (the blank label line and MODIFIERS), Over population, Starvation, Taxation, Military Presence, Culture and Art ; 0x4337aa-0x4337d3
SetDlgItemTextA 0x465a55(argument 1 dialog, 8 (text 8, the values), address of text) ; 0x4337d6-0x4337e2
if i32[0x4dd8b0] culture_component >= 0x19 (signed)     # 25, the culture cap ; 0x4337e7-0x4337ee
{
    SetDlgItemTextA 0x465a55(argument 1 dialog, 0xa (text 10), u32[0x4a1608] "Culture at Maximum") ; 0x4337f0-0x4337fb
}
DialogPlaceCenteredUpperThird 0x441339(argument 1 dialog)     # centered across, a third down the screen ; 0x433800-0x433803
return 1     # Windows gives the focus to the first control  ; 0x433808-0x43380d

# WM_COMMAND: OK (1) or the close box and Esc (2) end the dialog, Advice (9) opens the help
command: u16 control = u16 argument 3     # low 16 bits of wParam: the control id; the upper 16 bits of the register are 0 here ; 0x43380f
if trunc16(control - 1) < 2 (unsigned)     # control 1 or 2; the - 1 works on all 32 bits, the - 2 and its borrow on the low 16 ; 0x433813-0x433818
{
    EndDialog 0x4659a7(argument 1 dialog, argument 3)     # the whole 32-bit wParam (notification code 0 in the high 16 bits for a button), so 1 or 2; then to the return ; 0x433822-0x43382d
}
else if trunc16(control - 1 - 2 - 6) == 0     # control 9, Advice; any other control jumps to the return ; 0x43381a-0x433820
{
    HelpDialogOpenAtEntry 0x43b9d9(argument 1 dialog, 1, 0)     # topic 1 Colony Upkeep, child 0: the Morale entry (0x47dc5c); the modal help returns before this does ; 0x43382f-0x433836
}
return 1                                                     ; 0x43383b-0x433840

# WM_ERASEBKGND: tile the background
erase_background: DialogBackgroundErase 0x43b1e0(argument 1 dialog) ; 0x433842-0x433845
return 1                                                     ; 0x43384a-0x43384f

# WM_CTLCOLORSTATIC: tile the control and give its brush
static_color: i32 brush = DialogLabelBackgroundBrushChoose 0x43b177(argument 3 device_context, argument 4 control, u32[0x4dd8e0] background_tile_bitmap) ; 0x433851-0x43385d
return brush                                                 ; 0x433862

# WM_DRAWITEM: draw the picture in owner-drawn control 7 (argument 4 points to the DRAWITEMSTRUCT, the control id is not tested), then fall through to return 0
draw_item: PaintingDrawInOwnerDrawnControl 0x43acea(u32[argument 4 + 0x14] control_window, u32[argument 4 + 0x18] device_context, 0x481b7c picture_record)     # frame 10 of group 014; argument 4 is read again for each field ; 0x433864-0x433875
not_handled: return 0                                        ; 0x43387a
frame pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0x10      ; 0x43387c-0x433881
```
