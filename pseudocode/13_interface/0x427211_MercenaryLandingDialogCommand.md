# 0x427211 MercenaryLandingDialogCommand
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x427211 |
| Name | MercenaryLandingDialogCommand |
| Range | 0x427211-0x427297 134 sha256:4019621dbf3fc0baaa6b1438ec515afce137f314c30505be30d117e7edf9062e |
| System | 13 |
| File | 13_interface/0x427211_MercenaryLandingDialogCommand.md |
| Status | written |
| Build order | 8 |
| Tracker | 875 |
| Rules | F14.1; Assets: Videos |
| Arguments | stdcall ret 8; dialog:ptr@[ebp+8] (the mercenary landing picker, template 9875); command:u16@[ebp+0xc] (WM_COMMAND wParam, the low 16 bits read: the control id) |
| Returns | none (eax holds what the last call left; the caller 0x427297 returns 1 itself) |
| Reads | 0x4af4d4:i32 picked territory of the territory-picker dialogs; 0x57f638:u32 window of the black market dialog (13000, set by its initialization 0x45dec3); 0x4a1054:ptr text "Oolan's Advice" (message box title); 0x4a1378:ptr text "You may place your purchased unit in any territory that you own, providing there is room for it. ..." (the Advice text, the same as text 8); 0x481b6c picture record of the Oolan's Advice boxes (frame 9 of table 0x481adc; the address is used as a number) |
| Writes | none |
| Random | first generator x1 @0x42722b |
| Calls | 0x440696 FirstGeneratorNext; 0x42a970 VideoClipPickBySpeakerAndSituation; 0x454851 AdvisorClipPlayInDialog; 0x4659a7; 0x45a5fc MessageBoxShow |
| Called by | 0x427297 MercenaryLandingDialogProcedure |
| Data | dialogs.json; strings.json#tables.string_pointers; audio_video.json#tables.clip_picks |
| Tests |  |

## What it does

Handles the commands of the mercenary landing picker: OK (1) first, 1 time in 5 (a first-generator draw whose unsigned remainder by 5 is 0), plays a Skirineen situation 10 clip in the black market dialog's advisor box (0x57f638), then ends the dialog with the picked territory 0x4af4d4; Cancel (2) ends it with -2; Advice (9) shows an "Oolan's Advice" box with the dialog's own text 8; other ids do nothing.

## How it is used

Called by the picker's procedure 0x427297 for WM_COMMAND; a double-click on the map reaches it as OK, posted by 0x45eeeb. The purchase 0x427d5b lands the unit in the returned territory (command 42, 0x44628f) or shows "Unit Purchase Cancelled" for -2. Draw order: on OK only, this routine's own draw at 0x42722b, then, only when its remainder by 5 is 0, the one draw of 0x42a970 (made when the clip range is not empty); 0x454851 draws nothing.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                       ; 0x427211-0x427214
u16 command_id = u16[ebp + 0xc]     # argument 2, the WM_COMMAND wParam's low 16 bits: the control id ; 0x427215
if command_id == 1     # OK (also posted by a double-click on the map, 0x45eeeb); decrement of the id, tested for 0 ; 0x427219-0x42721c
    u32 draw = FirstGeneratorNext 0x440696()                  ; 0x42722b
    if draw mod 5 == 0     # unsigned division by 5, remainder kept: a 1 in 5 chance ; 0x427230-0x42723b
        ptr clip = VideoClipPickBySpeakerAndSituation 0x42a970(7, 10, -1)     # a random Skirineen (speaker 7) clip of situation 10 ; 0x42723d-0x427248
        if clip != 0                                          ; 0x42724a-0x42724c
            AdvisorClipPlayInDialog 0x454851(u32[0x57f638], 7, clip)     # 0x57f638 window of the black market dialog (13000): the clip plays in its advisor box ; 0x42724e-0x427257
        end
    end
    EndDialog 0x4659a7(argument 1, i32[0x4af4d4])     # 0x4af4d4 picked territory of the territory-picker dialogs: the dialog ends with the landing territory ; 0x42725c-0x42726a
else if command_id == 2     # Cancel ; 0x42721e-0x427221
    EndDialog 0x4659a7(argument 1, -2)     # the purchase 0x427d5b then shows "Unit Purchase Cancelled" and buys nothing ; 0x42726c-0x427276
else if command_id == 9     # Advice; any other id jumps straight to the return ; 0x427223-0x427229
    MessageBoxShow 0x45a5fc(u32[0x4a1054], u32[0x4a1378], 4, 0, 0x481b6c)     # 0x4a1054 title "Oolan's Advice"; 0x4a1378 the same text as the dialog's text 8; 0x481b6c picture record (frame 9 of table 0x481adc) ; 0x427278-0x42728d
end
frame pop ebx; pop ebp; ret 8     # eax holds what the last call left; the caller 0x427297 returns 1 itself ; 0x427292-0x427294
```
