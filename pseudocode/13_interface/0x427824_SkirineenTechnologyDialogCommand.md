# 0x427824 SkirineenTechnologyDialogCommand
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x427824 |
| Name | SkirineenTechnologyDialogCommand |
| Range | 0x427824-0x4279cc 424 sha256:68ecaa941766cc47e805f57d39aec9dc8cad433731ad68b12294e7468a906df7 |
| System | 13 |
| File | 13_interface/0x427824_SkirineenTechnologyDialogCommand.md |
| Status | written |
| Build order | 24 |
| Tracker | 886 |
| Rules | Formulas 14; Assets: Videos; F37.7 (.404628); UI U6.3 + F37.3 |
| Arguments | stdcall ret 8; dialog:ptr@[ebp+8] (window of the Skirineen technology dialog, template 10250 with procedure 0x4279cc); command_word:u32@[ebp+0xc] (WM_COMMAND wParam: control id in the low 16 bits, notification code in the high 16 bits) |
| Returns | none (eax is left as the last call left it; the dialog procedure 0x4279cc returns 1) |
| Reads | 0x47fa78:ptr local player record (+ 0xc i32 treasury); 0x4bf7dc:i32 technology offer list + 0 offered technology number (8-byte entries, entry i at 0x4bf7dc + 8 x i, at most 16); 0x4bf7e0:i32 technology offer list + 4 price shown for the offer (4 x research cost + 250); 0x4a1494:ptr text 'Not Enough Credits'; 0x4a1498:ptr text 'You do not have enough funds for this technology! ...'; 0x481bec message box picture record (the address is passed) |
| Writes | 0x57f63c:u32 Skirineen deal made flag (set to 1; cleared by 0x45dec3; no instruction reads it); through callees: the purchase (0x4462e1 > 0x4275ed) and the offer list 0x4bf7dc and count 0x4bf85c (0x4274fb) |
| Random | none |
| Calls | 0x465a61; 0x42775a SkirineenTechnologyDialogListSelectionGet; 0x45417a MovieAndAdvisorClipWindowsClose; 0x4659a7; 0x45a5fc MessageBoxShow; 0x4542a7 AdvisorClipWindowClose; 0x4462e1 SendSkirineenTechnologyPurchase; 0x44c27b ToolbarReadoutsRefresh; 0x4274fb SkirineenTechnologyOfferRemove; 0x43b9d9 HelpDialogOpenAtEntry; 0x42a970 VideoClipPickBySpeakerAndSituation; 0x454851 AdvisorClipPlayInDialog; 0x427695 SkirineenTechnologyDialogOfferDescriptionShow |
| Called by | 0x4279cc SkirineenTechnologyDialogProcedure |
| Data | dialogs.json#dialogs.10250; strings.json#tables.string_pointers; strings.json#tables.help_tree; audio_video.json#tables.clip_picks |
| Tests |  |

## What it does

Handles the controls of the Skirineen technology dialog 10250 (Formulas 14, .425031): Buy (1) with no row selected closes with 0; when the local treasury is below the offer's shown price (signed) it shows 'Not Enough Credits' and closes with 0; else it sends and applies command 43 for the offer's technology (0x4462e1), refreshes the readouts, marks a deal made, closes with the wParam and removes the offer (0x4274fb). Cancel (2) closes with the wParam; Advice (10) opens help topic 3 (Technology) at entry t - 1 for the selected technology t, or the topic itself with no row selected, then plays a Skirineen situation 7 clip; every notification of list 6 redescribes the selection (0x427695, technology 0 with none); case 9 (help topic 9, entry 1 Buying Technology, and the clip) has no control in the template.

## How it is used

Called by the dialog procedure 0x4279cc for WM_COMMAND (at 0x427a1f, with the wParam); the dialog is opened by Purchase Technology of the black market (0x45dc91), whose caller 0x45dd65 does not read the result. Draw order: it draws nothing itself; Advice makes, after the help dialog closes, the one first-generator draw of 0x42a970 (0x42a9e8) for the Skirineen clip, made only when the clip range is not empty (the help dialog draws only for an entry whose clip number is 1353, in HelpDialogEntryShow 0x43b4d7); a completed Buy has no draw of its own path but the purchase 0x4462e1 > 0x4275ed opens, for the local player, the technology's help entry and, when the bought technology was the current research and another is open, the research dialog 10250 (procedure 0x45b091: its initialization 0x45ac91 picks a situation 17 clip with 0x42a970 and its commands 0x45af0f may draw); a refused or empty Buy, Cancel and the list draw nothing.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi ; 0x427824-0x427829
u32 command_word = argument 2     # WM_COMMAND wParam: control id in the low 16 bits, notification code in the high 16 bits ; 0x42782a
ptr dialog = argument 1     # the Skirineen technology dialog (template 10250, procedure 0x4279cc) ; 0x42782d
u32 control = zx16(trunc16(command_word))                        ; 0x427830
if control > 0xa (unsigned), go to done     # ids above 10: nothing ; 0x427833-0x427836
switch control (table 0x427843): case 1 -> buy; case 2 -> cancel; case 6 -> list; case 9 -> buying_technology_help; case 10 -> advice; cases 0, 3, 4, 5, 7, 8 -> done ; 0x42783c
# table 0x427843, 44 bytes (jump)

# control 1, Buy
buy: i32 row = SkirineenTechnologyDialogListSelectionGet 0x42775a(GetDlgItem 0x465a61(dialog, 6))     # the selected row of offer list 6, -1 with none ; 0x42786f-0x427878
if row == -1                                                     ; 0x42787d-0x427882
    MovieAndAdvisorClipWindowsClose 0x45417a()                   ; 0x427884
    EndDialog 0x4659a7(dialog, 0)     # nothing selected: the dialog just closes ; 0x427889-0x42788c
    go to done                                                   ; 0x427891
end
if i32[u32[0x47fa78] + 0xc] < i32[0x4bf7e0 + row * 8] (signed)     # 0x47fa78 local player record + 0xc treasury below 0x4bf7e0 the offer's shown price (offer entry + 4) ; 0x427896-0x4278a5
    MessageBoxShow 0x45a5fc(u32[0x4a1494], u32[0x4a1498], 4, 0, 0x481bec)     # "Not Enough Credits": "You do not have enough funds for this technology! ...", OK button, no advice, picture record 0x481bec ; 0x4278a7-0x4278bc
    MovieAndAdvisorClipWindowsClose 0x45417a()                   ; 0x4278c1
    EndDialog 0x4659a7(dialog, 0)                                ; 0x4278c6-0x4278c9
    go to done                                                   ; 0x4278ce
end
AdvisorClipWindowClose 0x4542a7()                                ; 0x4278d3
SendSkirineenTechnologyPurchase 0x4462e1(u32[0x47fa78], u32[0x4bf7dc + row * 8])     # command 43 with the offer's technology (offer entry + 0); applied on this machine at once (0x4275ed: charge, help entry, maybe the research dialog), while this dialog is still open ; 0x4278d8-0x4278e5
MovieAndAdvisorClipWindowsClose 0x45417a()                       ; 0x4278ea
ToolbarReadoutsRefresh 0x44c27b(u32[0x47fa78])     # treasury and turn readouts, stats bar ; 0x4278ef-0x4278f5
u32[0x57f63c] = 1     # Skirineen deal made flag (cleared by 0x45dec3; no instruction reads it) ; 0x4278fa
EndDialog 0x4659a7(dialog, command_word)     # ends with the whole wParam (1 for a click on Buy); the opener 0x45dc91's caller does not read it ; 0x427904-0x427906
SkirineenTechnologyOfferRemove 0x4274fb(row)     # the bought offer leaves the list ; 0x42790b-0x42790c
go to done                                                       ; 0x427911

# control 2, Cancel
cancel: MovieAndAdvisorClipWindowsClose 0x45417a()               ; 0x427916
EndDialog 0x4659a7(dialog, command_word)     # ends with the whole wParam (2 for Cancel, Esc or the close box) ; 0x42791b-0x42791d
go to done                                                       ; 0x427922

# control 10, Advice
advice: AdvisorClipWindowClose 0x4542a7()                        ; 0x427927
i32 row = SkirineenTechnologyDialogListSelectionGet 0x42775a(GetDlgItem 0x465a61(dialog, 6)) ; 0x42792c-0x427935
i32 entry = -1     # no row selected: the Technology topic's own entry ; 0x42793a-0x427944
if row != -1, entry = i32[0x4bf7dc + row * 8] - 1     # the offered technology t: entry t - 1 of the Technology topic ; 0x427946-0x42794d
HelpDialogOpenAtEntry 0x43b9d9(dialog, 3, entry)     # topic 3 Technology; modal, returns when the help closes ; 0x42794e-0x427952
ptr clip = VideoClipPickBySpeakerAndSituation 0x42a970(7, 7, -1)     # Skirineen (speaker 7), situation 7, random variant: one first-generator draw ; 0x427957-0x42795d
if clip != 0                                                     ; 0x427962-0x427966
    AdvisorClipPlayInDialog 0x454851(dialog, 7, clip)            ; 0x427968-0x42796c
end
go to done                                                       ; 0x427971

# control 9: no control of template 10250 has this id, so this case is never reached
buying_technology_help: AdvisorClipWindowClose 0x4542a7()        ; 0x427973
HelpDialogOpenAtEntry 0x43b9d9(dialog, 9, 1)     # topic 9 Black Market, entry 1 Buying Technology ; 0x427978-0x42797d
ptr clip = VideoClipPickBySpeakerAndSituation 0x42a970(7, 7, -1) ; 0x427982-0x427988
if clip != 0                                                     ; 0x42798d-0x427991
    AdvisorClipPlayInDialog 0x454851(dialog, 7, clip)            ; 0x427993-0x427997
end
go to done                                                       ; 0x42799c

# control 6, the offer list: every notification code, a double-click included, only redescribes
list: i32 row = SkirineenTechnologyDialogListSelectionGet 0x42775a(GetDlgItem 0x465a61(dialog, 6)) ; 0x42799e-0x4279a7
i32 technology = 0     # no row selected               ; 0x4279ac-0x4279b5
if row != -1, technology = i32[0x4bf7dc + row * 8]     # the offer's technology ; 0x4279b7
SkirineenTechnologyDialogOfferDescriptionShow 0x427695(dialog, technology) ; 0x4279be-0x4279c0
done: frame pop edi; pop esi; pop ebx; pop ebp; ret 8     # returns nothing; eax is left as the last call left it ; 0x4279c5-0x4279c9
```
