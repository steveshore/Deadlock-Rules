# 0x45dd65 SkirineenMarketDialogCommand
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45dd65 |
| Name | SkirineenMarketDialogCommand |
| Range | 0x45dd65-0x45dec3 350 sha256:e568e176fe1b0a37e877b20a5a27720a397f032c81325f2b5bd917c3a4af1e3a |
| System | 13 |
| File | 13_interface/0x45dd65_SkirineenMarketDialogCommand.md |
| Status | written |
| Build order | 25 |
| Tracker | 2040 |
| Rules | Black market; Assets: Videos + .278074; .404628 |
| Arguments | stdcall ret 8; dialog:u32@[ebp+8] (window of the black market dialog 13000 Choose Your Poison); command_word:u32@[ebp+0xc] (WM_COMMAND wParam: control id in the low 16 bits, notification code in the high 16 bits, not tested) |
| Returns | none (eax is left as the last step left it; the procedure 0x45df90 returns 1) |
| Reads | 0x57f640:u32 clip record of the black market dialog (read back right after it is written, passed to 0x454851) |
| Writes | 0x57f640:u32 clip record of the black market dialog = the clip 0x42a970 picked, 0 when its range is empty (also set by the initialization 0x45dec3); through callees: the purchases of the four purchase dialogs (0x45dc4f, 0x45dc70, 0x45dc91, 0x45dcb2) |
| Random | none |
| Calls | 0x4542a7 AdvisorClipWindowClose; 0x45dc4f SkirineenResourceTradeDialogOpen; 0x42a970 VideoClipPickBySpeakerAndSituation; 0x454851 AdvisorClipPlayInDialog; 0x45dc70 SkirineenMercenaryDialogOpen; 0x45dc91 SkirineenTechnologyDialogOpen; 0x45dcb2 SkirineenInformationPurchaseDialogOpen; 0x43b9d9 HelpDialogOpenAtEntry; 0x4659a7 |
| Called by | 0x45df90 SkirineenMarketDialogProcedure |
| Data | dialogs.json#dialogs.13000; audio_video.json#tables.clip_picks |
| Tests |  |

## What it does

Handles the buttons of the black market dialog 13000 by the control id (the low 16 bits): each of Purchase Resources (10), Purchase Information (11), Purchase Technology (12) and Purchase Arms (13) closes the advisor box movie (0x4542a7), runs its purchase (0x45dc4f, 0x45dcb2, 0x45dc91, 0x45dc70) and, when it returns, picks a Skirineen situation 0 clip (0x42a970(7, 0, -1)) into 0x57f640 and plays it in the dialog's advisor box (0x454851) when there is one; Advice (9) does the same with help topic 9 Black Market (0x43b9d9(dialog, 9, -1)) and situation 3; Done (2) ends the dialog with the whole wParam; every other id does nothing.

## How it is used

Called only by the dialog procedure 0x45df90 for WM_COMMAND (at 0x45dfe6). Draw order: it draws nothing itself; for a Purchase button, first the draws made while the purchase dialog is open (its procedure 0x426b88, 0x427f24 or 0x4279cc; for Information the picker 0x426593, which draws nothing, and the purchase 0x44632e > 0x45dbb8, which draws nothing: its network send 0x446945 waits only for a computer player, 0x446989), then one first-generator draw in 0x42a970 at 0x42a9e8 for the situation 0 clip (when the range is not empty); for Advice, first the help dialog's draws (only for an entry whose clip number is 1353, 0x43b4d7), then one 0x42a970 draw for situation 3; Done draws nothing; 0x4542a7 and 0x454851 draw nothing (a clip that plays draws later in the idle loop 0x4539a6).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                           ; 0x45dd65-0x45dd68
u32 command_word = argument 2     # WM_COMMAND wParam: control id in the low 16 bits, notification code in the high 16 bits ; 0x45dd69
u32 dialog = argument 1     # window of the black market dialog 13000 Choose Your Poison ; 0x45dd6c
u32 control = zx16(trunc16(command_word))     # the control id; the notification code is not tested ; 0x45dd6f
if control > 0xd (unsigned), go to done     # ids above 13: nothing ; 0x45dd72-0x45dd75
switch control (table 0x45dd82): case 2 -> done_button; case 9 -> advice; case 10 -> purchase_resources; case 11 -> purchase_information; case 12 -> purchase_technology; case 13 -> purchase_arms; cases 0, 1, 3, 4, 5, 6, 7, 8 -> done ; 0x45dd7b
# table 0x45dd82, 56 bytes (jump)

# control 10, Purchase Resources...
purchase_resources: AdvisorClipWindowClose 0x4542a7()     # closes the advisor box movie of this dialog ; 0x45ddba
SkirineenResourceTradeDialogOpen 0x45dc4f(dialog)     # Black Market Resources 13900, modal, this dialog as parent; returns when it closes ; 0x45ddbf-0x45ddc0
u32[0x57f640] = VideoClipPickBySpeakerAndSituation 0x42a970(7, 0, -1)     # 0x57f640 clip record of the black market dialog: Skirineen (speaker 7), situation 0, a random clip (one first-generator draw when the range is not empty); 0 when the range is empty ; 0x45ddc5-0x45ddcb, 0x45ddd0
if u32[0x57f640] != 0                                            ; 0x45ddd5-0x45ddd7
    AdvisorClipPlayInDialog 0x454851(dialog, 7, u32[0x57f640])     # plays it in this dialog's advisor box ; 0x45dddd-0x45dde6
end
go to done                                                       ; 0x45ddeb

# control 13, Purchase Arms...
purchase_arms: AdvisorClipWindowClose 0x4542a7()                 ; 0x45ddf0
SkirineenMercenaryDialogOpen 0x45dc70(dialog)     # the mercenary list 12700, modal, lParam 13 ; 0x45ddf5-0x45ddf6
u32[0x57f640] = VideoClipPickBySpeakerAndSituation 0x42a970(7, 0, -1)     # Skirineen situation 0 ; 0x45ddfb-0x45de01, 0x45de06
if u32[0x57f640] != 0                                            ; 0x45de0b-0x45de0d
    AdvisorClipPlayInDialog 0x454851(dialog, 7, u32[0x57f640])   ; 0x45de13-0x45de1c
end
go to done                                                       ; 0x45de21

# control 12, Purchase Technology...
purchase_technology: AdvisorClipWindowClose 0x4542a7()           ; 0x45de26
SkirineenTechnologyDialogOpen 0x45dc91(dialog)     # the technology list 10250 with procedure 0x4279cc, modal, lParam 0 ; 0x45de2b-0x45de2c
u32[0x57f640] = VideoClipPickBySpeakerAndSituation 0x42a970(7, 0, -1)     # Skirineen situation 0 ; 0x45de31-0x45de37, 0x45de3c
if u32[0x57f640] != 0                                            ; 0x45de41-0x45de43
    AdvisorClipPlayInDialog 0x454851(dialog, 7, u32[0x57f640])   ; 0x45de45-0x45de4e
end
go to done                                                       ; 0x45de53

# control 11, Purchase Information...
purchase_information: AdvisorClipWindowClose 0x4542a7()          ; 0x45de55
SkirineenInformationPurchaseDialogOpen 0x45dcb2(dialog)     # 'Insufficient Funds' below 25 credits, else the spy report picker 9875 and the purchase ; 0x45de5a-0x45de5b
u32[0x57f640] = VideoClipPickBySpeakerAndSituation 0x42a970(7, 0, -1)     # Skirineen situation 0, also when no picker was opened ; 0x45de60-0x45de66, 0x45de6b
if u32[0x57f640] != 0                                            ; 0x45de70-0x45de72
    AdvisorClipPlayInDialog 0x454851(dialog, 7, u32[0x57f640])   ; 0x45de74-0x45de7d
end
go to done                                                       ; 0x45de82

# control 9, Advice
advice: AdvisorClipWindowClose 0x4542a7()                        ; 0x45de84
HelpDialogOpenAtEntry 0x43b9d9(dialog, 9, -1)     # help topic 9 Black Market, the topic's own entry; modal, returns when the help closes ; 0x45de89-0x45de8e
u32[0x57f640] = VideoClipPickBySpeakerAndSituation 0x42a970(7, 3, -1)     # Skirineen situation 3 ; 0x45de93-0x45de99, 0x45de9e
if u32[0x57f640] != 0                                            ; 0x45dea3-0x45dea5
    AdvisorClipPlayInDialog 0x454851(dialog, 7, u32[0x57f640])   ; 0x45dea7-0x45deb0
end
go to done                                                       ; 0x45deb5

# control 2, Done (also Esc and the close box)
done_button: EndDialog 0x4659a7(dialog, command_word)     # ends with the whole wParam (2 for a click, Esc or the close box); neither opener 0x42b445 nor 0x4359ac reads the result ; 0x45deb7-0x45deb9

done: frame pop ebx; pop ebp; ret 8                              ; 0x45debe-0x45dec0
```
