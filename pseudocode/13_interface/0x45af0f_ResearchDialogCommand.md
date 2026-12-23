# 0x45af0f ResearchDialogCommand
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45af0f |
| Name | ResearchDialogCommand |
| Range | 0x45af0f-0x45b091 386 sha256:1aa6a03a77d0c53c0cd112ad2cc7df30e0a253f77ff9f5673a3c7cc4cfb2a296 |
| System | 13 |
| File | 13_interface/0x45af0f_ResearchDialogCommand.md |
| Status | written |
| Build order | 24 |
| Tracker | 1973 |
| Rules | F37.5 + F24.2; F37.12 |
| Arguments | stdcall ret 8; dialog:ptr@[ebp+8] (the Assign Research Project dialog, template 10250); command_word:u32@[ebp+0xc] (WM_COMMAND wParam: control id in the lower 16 bits, notification in the upper 16, never compared) |
| Returns | none (eax holds what the last call left; the procedure 0x45b091 returns 1 itself) |
| Reads | 0x499c20:u32 tutorial runs; 0x57f2a8:u32 the technology list box (control 6, set by 0x45ac91); 0x57f2a4:i32 the dialog's technology; 0x57f2a0:i32 research at the dialog's opening (set by 0x45ac91); 0x47fa78:ptr local player record: + 0 (i8 player number, read sign-extended), + 2 (i8 race, the speaker) |
| Writes | 0x499c30:u32 tutorial step action done (1 on OK while the tutorial runs: a technology chosen, step 49); 0x57f2a4:i32 the dialog's technology (the selected technology on OK and Advice, or the automatic pick on OK with none); through SendResearchChoice 0x445e48 the local player's research choice |
| Random | first generator x1 @0x45b048 |
| Calls | 0x45ac65 ResearchDialogSelectedTechnology; 0x44ddb9 ResearchAutomaticPick; 0x445e48 SendResearchChoice; 0x4242c8 StatsBarResearchDraw; 0x4659a7; 0x44d4b6 TutorialLastMessageShowAgain; 0x4542a7 AdvisorClipWindowClose; 0x43b9d9 HelpDialogOpenAtEntry; 0x42a970 VideoClipPickBySpeakerAndSituation; 0x454851 AdvisorClipPlayInDialog; 0x45aae7 ResearchDialogTechnologyDetailsShow; 0x440696 FirstGeneratorNext |
| Called by | 0x45b091 ResearchDialogProcedure |
| Data | dialogs.json; audio_video.json#tables.clip_picks; strings.json#tables.help_tree |
| Tests |  |

## What it does

Handles the Assign Research Project dialog's commands by control id (the lower 16 bits of wParam): OK marks the tutorial step's action done, takes the list's selected technology (the automatic pick 0x44ddb9 when none is selected), sends it when it differs from the research at opening (0x445e48), redraws the stats bar's Research part and ends the dialog with wParam; Cancel ends the dialog with wParam, but in the tutorial shows the current message again and leaves it open; Advice, with a technology t selected, closes the advisor movie, opens help entry t - 1 of the Technology topic and then, outside the tutorial, plays a random situation 0 clip (the clip is drawn in both cases); any command from list 6 refills the panel for the selected technology and draws a first-generator number, playing a random situation 14 clip when it is a multiple of 10 and no tutorial runs.

## How it is used

Called by the dialog's procedure 0x45b091 for WM_COMMAND. Draw order: list 6: first its own draw (first generator, 0x45b048; every notification of the list, also in the tutorial), then, at a multiple of 10 with no tutorial, the draw of 0x42a970 (first generator, 0x42a9e8, when the clip range is not empty); Advice: after the help dialog closes, the draw of 0x42a970 (0x42a9e8, also in the tutorial), while the help dialog 0x43b9d9 draws only as its own cells say (0x42a970 through 0x43b4d7 for an entry whose clip number is 1353, which the Technology entries it opens at are not); OK and Cancel draw nothing (0x44ddb9, 0x445e48, 0x4242c8, 0x44d4b6 have Random none), nor does 0x45aae7 (its colony summary is only a forecast, spec .344005).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi             ; 0x45af0f-0x45af13
u32 command_word = argument 2     # the WM_COMMAND wParam: control id in the lower 16 bits, notification in the upper 16 ; 0x45af14
ptr dialog = argument 1     # the Assign Research Project dialog (template 10250) ; 0x45af17
u16 control = trunc16(command_word)     # only the control id is compared, never the notification ; 0x45af1a
# switch on control by subtraction from the 16-bit register: 1 -> ok, 2 -> cancel, 6 -> list, 10 -> advice, any other id -> done
if control == 1, go to ok     # control - 1 is 0 ; 0x45af1c-0x45af1f
if control == 2, go to cancel     # then - 1 ; 0x45af21-0x45af24
if control == 6, go to list     # then - 4 ; 0x45af2a-0x45af2e
if control == 10, go to advice     # then - 4 ; 0x45af34-0x45af38
go to done                                                   ; 0x45af3e

# control 1, OK (also Enter)
ok: if u32[0x499c20] != 0     # 0x499c20 tutorial runs ; 0x45af43-0x45af4a
    u32[0x499c30] = 1     # 0x499c30 tutorial step action done: a technology chosen (step 49) ; 0x45af4c
end
u32[0x57f2a4] = ResearchDialogSelectedTechnology 0x45ac65(u32[0x57f2a8])     # 0x57f2a4 the dialog's technology; 0x57f2a8 the technology list box; -1 with no selection ; 0x45af56-0x45af61
if u32[0x57f2a4] == -1                                       ; 0x45af66-0x45af6d
    u32[0x57f2a4] = ResearchAutomaticPick 0x44ddb9(u32[0x47fa78], 0)     # 0x47fa78 local player record; the first open technology, 0 for none ; 0x45af6f-0x45af7c
end
if u32[0x57f2a4] != u32[0x57f2a0]     # 0x57f2a0 research at the dialog's opening ; 0x45af81-0x45af8c
    SendResearchChoice 0x445e48(sx8(i8[u32[0x47fa78]]), u32[0x57f2a4])     # local player record + 0 player number ; 0x45af8e-0x45af9d
end
StatsBarResearchDraw 0x4242c8()     # the stats bar's Research part redrawn ; 0x45afa2
EndDialog 0x4659a7(dialog, command_word)     # the dialog's result is the whole wParam (1 for the button) ; 0x45afa7-0x45afa9
go to done                                                   ; 0x45afae

# control 2, Cancel (also Esc and the close box)
cancel: if u32[0x499c20] != 0     # tutorial runs: refused, the dialog stays open ; 0x45afb3-0x45afba
    TutorialLastMessageShowAgain 0x44d4b6()                  ; 0x45afbc
    go to done                                               ; 0x45afc1
end
EndDialog 0x4659a7(dialog, command_word)     # the result is the whole wParam (2 for the button); no change sent ; 0x45afc6-0x45afc8
go to done                                                   ; 0x45afcd

# control 10, Advice
advice: u32[0x57f2a4] = ResearchDialogSelectedTechnology 0x45ac65(u32[0x57f2a8])     # the selected technology, -1 with none ; 0x45afd2-0x45afdd
if i32[0x57f2a4] <= 0 (signed), go to done     # no selection: nothing ; 0x45afe2-0x45afe9
AdvisorClipWindowClose 0x4542a7()     # the advisor box movie closed ; 0x45afef
HelpDialogOpenAtEntry 0x43b9d9(dialog, 3, u32[0x57f2a4] - 1)     # the Technology topic (3), entry technology - 1; modal ; 0x45aff4-0x45affe
ptr clip = VideoClipPickBySpeakerAndSituation 0x42a970(sx8(i8[u32[0x47fa78] + 2]), 0, -1)     # the local race (player + 2), situation 0, a random clip; picked also in the tutorial ; 0x45b003-0x45b011
if clip != 0 and u32[0x499c20] == 0     # a clip and no tutorial ; 0x45b016-0x45b021
    AdvisorClipPlayInDialog 0x454851(dialog, sx8(i8[u32[0x47fa78] + 2]), clip)     # plays it in the advisor box ; 0x45b023-0x45b02f
end
go to done                                                   ; 0x45b034

# control 6, the technology list (every notification: selection change, double-click, focus gained or lost)
list: ResearchDialogTechnologyDetailsShow 0x45aae7(dialog, ResearchDialogSelectedTechnology 0x45ac65(u32[0x57f2a8]))     # the panel for the selected technology (-1 with none, not tested) ; 0x45b036-0x45b043
u32 draw = FirstGeneratorNext 0x440696()                     ; 0x45b048
if draw mod 10 == 0 and u32[0x499c20] == 0     # unsigned remainder: 1 time in 10, and no tutorial (tested after the draw) ; 0x45b04d-0x45b061
    clip = VideoClipPickBySpeakerAndSituation 0x42a970(sx8(i8[u32[0x47fa78] + 2]), 0xe, -1)     # the local race, situation 14 (research changed), a random clip ; 0x45b063-0x45b071
    if clip != 0                                             ; 0x45b076-0x45b078
        AdvisorClipPlayInDialog 0x454851(dialog, sx8(i8[u32[0x47fa78] + 2]), clip) ; 0x45b07a-0x45b086
    end
end
done: frame pop esi; pop ebx; pop ebp; ret 8     # eax holds what the last call left; the procedure 0x45b091 returns 1 itself ; 0x45b08b-0x45b08e
```
