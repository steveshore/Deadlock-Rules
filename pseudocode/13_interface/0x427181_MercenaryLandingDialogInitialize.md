# 0x427181 MercenaryLandingDialogInitialize
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x427181 |
| Name | MercenaryLandingDialogInitialize |
| Range | 0x427181-0x4271fc 123 sha256:b9e26159a1285d674a908b7704b816a635cdfa4aa8ecf8283422f7a403cf26a6 |
| System | 13 |
| File | 13_interface/0x427181_MercenaryLandingDialogInitialize.md |
| Status | written |
| Build order | 8 |
| Tracker | 873 |
| Rules | F14.1; Assets: Videos |
| Arguments | stdcall ret 4; dialog:ptr@[ebp+8] (the mercenary landing picker, template 9875 with procedure 0x427297) |
| Returns | none (eax holds what the last call left; the caller 0x427297 returns 1 itself) |
| Reads | 0x4a1370:ptr text "Purchased Units Arriving" (the dialog's title); 0x4a1378:ptr text "You may place your purchased unit in any territory that you own, providing there is room for it. ..." (text 8); 0x57f638:u32 window of the black market dialog (13000, set by its initialization 0x45dec3) |
| Writes | none |
| Random | first generator x1 @0x4271c6 |
| Calls | 0x465aaf; 0x465a55; 0x4350f5 FlagBitsOfAllTerritoriesClear; 0x427018 MercenaryLandingTerritoriesMark; 0x427140 MercenaryLandingFirstAllowedTerritorySelect; 0x4659a7; 0x45ed91 TerritoryPickerMapWindowMake; 0x440696 FirstGeneratorNext; 0x42a970 VideoClipPickBySpeakerAndSituation; 0x454851 AdvisorClipPlayInDialog |
| Called by | 0x427297 MercenaryLandingDialogProcedure |
| Data | dialogs.json; strings.json#tables.string_pointers; audio_video.json#tables.clip_picks |
| Tests |  |

## What it does

Sets up the mercenary landing picker: titles it "Purchased Units Arriving" and sets its text 8, clears the picked and barred marks of every territory (0x4350f5), marks where the bought unit may land (0x427018) and picks the lowest-numbered such territory (0x427140); with none it ends the dialog with -1, otherwise it makes the territory map (0x45ed91). Then, in both cases, 1 time in 5 (a first-generator draw whose unsigned remainder by 5 is 0) it plays a Skirineen situation 9 clip in the black market dialog's advisor box (0x57f638).

## How it is used

Called by the picker's procedure 0x427297 for WM_INITDIALOG; the picker is opened by the mercenary purchase 0x427d5b, which shows "Nowhere To Place Unit" for the result -1. Draw order: this routine's own draw at 0x4271c6 after the map is made or the dialog ended, then, only when its remainder by 5 is 0, the one draw of 0x42a970 (made when the clip range is not empty); 0x4350f5, 0x427018, 0x427140, 0x45ed91 and 0x454851 draw nothing.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                       ; 0x427181-0x427184
ptr dialog = argument 1     # the mercenary landing picker (template 9875, procedure 0x427297) ; 0x427185
SetWindowTextA 0x465aaf(dialog, u32[0x4a1370])     # 0x4a1370 text "Purchased Units Arriving" (the dialog's title) ; 0x427188-0x42718f
SetDlgItemTextA 0x465a55(dialog, 8, u32[0x4a1378])     # 0x4a1378 text "You may place your purchased unit in any territory that you own, providing there is room for it. ..." into text 8 ; 0x427194-0x42719d
FlagBitsOfAllTerritoriesClear 0x4350f5(6)     # clears bits 0x2 (picked) and 0x4 (barred) of + 0x1c on every territory ; 0x4271a2-0x4271a4
MercenaryLandingTerritoriesMark 0x427018()     # bars every territory, then frees those where the bought unit may land ; 0x4271a9
i32 first_territory = MercenaryLandingFirstAllowedTerritorySelect 0x427140()     # picks the lowest-numbered free territory (0x4af4d4), -1 when none ; 0x4271ae
if first_territory + 1 == 0     # no territory where the unit may land ; 0x4271b3-0x4271b4
    EndDialog 0x4659a7(dialog, -1)     # ends with -1 once this message returns (the purchase 0x427d5b then shows "Nowhere To Place Unit"); then goes on to the draw below ; 0x4271b6-0x4271be
else
    TerritoryPickerMapWindowMake 0x45ed91(dialog)     # makes and draws the territory map, places the dialog in the upper third of the screen ; 0x4271c0-0x4271c1
end
u32 draw = FirstGeneratorNext 0x440696()     # made whether or not a territory was found ; 0x4271c6
if draw mod 5 == 0     # unsigned division by 5, remainder kept: a 1 in 5 chance ; 0x4271cb-0x4271d6
    ptr clip = VideoClipPickBySpeakerAndSituation 0x42a970(7, 9, -1)     # a random Skirineen (speaker 7) clip of situation 9 ; 0x4271d8-0x4271e3
    if clip != 0                                              ; 0x4271e5-0x4271e7
        AdvisorClipPlayInDialog 0x454851(u32[0x57f638], 7, clip)     # 0x57f638 window of the black market dialog (13000, set by its initialization 0x45dec3): the clip plays in that dialog's advisor box, as 9875 has none ; 0x4271e9-0x4271f2
    end
end
frame pop ebx; pop ebp; ret 4     # eax holds what the last call left; the caller 0x427297 returns 1 itself ; 0x4271f7-0x4271f9
```
