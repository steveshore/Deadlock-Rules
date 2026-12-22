# 0x4359ac SkirineenMarketOpenByPlayer
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4359ac |
| Name | SkirineenMarketOpenByPlayer |
| Range | 0x4359ac-0x435a36 138 sha256:f44f7c89513467f069cbe9cc1ab5e0d53e417ddb600bc8923309c8ce89cab873 |
| System | 10 |
| File | 10_missions_events/0x4359ac_SkirineenMarketOpenByPlayer.md |
| Status | written |
| Build order | 10 |
| Tracker | 1134 |
| Rules | Black market; Assets: Videos + F37.1; F37.6 |
| Arguments | cdecl, no arguments |
| Returns | none (eax is left as the last step left it) |
| Reads | 0x478538:u32 never written, always 0 (not 0 would stop the farewell clip); 0x4dd8bc:u32 program handle; 0x4dd8c4:u32 main window; clip + 2 (ptr clip file name), + 6 (i16 transcript string id) (clip table entry 0x4a7724 + 8 x clip, returned by 0x42a970) |
| Writes | none (the dialog's initialization 0x45dec3 sets the next-visit turn 0x478eb4 through 0x42b445(1)) |
| Random | first generator x1 @0x4359e1 |
| Calls | 0x45417a MovieAndAdvisorClipWindowsClose; 0x465ab5; 0x440696 FirstGeneratorNext; 0x42a970 VideoClipPickBySpeakerAndSituation; 0x465917; 0x454402 MoviePopUpClipPlayAndWait |
| Called by | 0x444b09 MainWindowCommand; ptr@0x480e90; ptr@0x4812b0 |
| Data | dialogs.json; audio_video.json#tables.clip_picks |
| Tests |  |

## What it does

The black market command (menu 310, toolbar Black Market button): closes any open advisor video window (0x45417a), opens the black market dialog 13000 'Choose Your Poison' as opened by the player (lParam 0), and after it closes plays the Skirineen farewell clip (situation 6) as a pop-up one time in 3 (a draw's remainder of 3 is 0).

## How it is used

Called by the menu and toolbar command switch 0x444b09 and through two pointers in data (0x480e90, 0x4812b0). Draw order: first the draws made while dialog 13000 is open (its initialization runs 0x42b445(1), one draw, and picks a clip with 0x42a970, one draw; the purchase dialogs inside it may draw more); then its own draw at 0x4359e1; when the remainder of 3 is 0, one draw in the clip picker 0x42a970.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x100; push ebx     # 256-byte local text buffer ; 0x4359ac-0x4359b5
MovieAndAdvisorClipWindowsClose 0x45417a()     # close the open advisor video window, if any, and redraw the main window ; 0x4359b6
DialogBoxParamA 0x465ab5(u32[0x4dd8bc], 0x32c8, u32[0x4dd8c4], 0x45df90, 0)     # program handle; dialog 13000 'Choose Your Poison'; parent the main window; procedure 0x45df90; lParam 0 = opened by the player (its initialization 0x45dec3 plays Skirineen situation 7 and runs 0x42b445(1)); returns when it closes ; 0x4359bb-0x4359d3
if u32[0x478538] == 0     # never written, always 0               ; 0x4359d8-0x4359df
{
    u32 draw = FirstGeneratorNext 0x440696()     # 0 to 32,767      ; 0x4359e1
    if draw mod 3 == 0     # unsigned division by 3, the remainder kept: 1 time in 3 ; 0x4359e6-0x4359f1
    {
        ptr clip = VideoClipPickBySpeakerAndSituation 0x42a970(7, 6, -1)     # clip picker: speaker 7 Skirineen, situation 6 market chatter (leaving), a random clip; 0 when there is none ; 0x4359f3-0x4359fe
        if clip != 0                                                 ; 0x435a00-0x435a02
        {
            LoadStringA 0x465917(u32[0x4dd8bc], sx16(i16[clip + 6]), address of text[0x100], 0x100)     # the clip's transcript (string id at + 6) ; 0x435a04-0x435a1b
            MoviePopUpClipPlayAndWait 0x454402(u32[clip + 2], 1, address of text)     # play the clip as a pop-up (name pointer at + 2) with the transcript as caption ; 0x435a20-0x435a2c
        }
    }
}
frame pop ebx; mov esp, ebp; pop ebp; ret                             ; 0x435a31-0x435a35
```
