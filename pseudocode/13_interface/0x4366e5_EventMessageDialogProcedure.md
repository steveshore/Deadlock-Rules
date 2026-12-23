# 0x4366e5 EventMessageDialogProcedure
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4366e5 |
| Name | EventMessageDialogProcedure |
| Range | 0x4366e5-0x43694d 616 sha256:f5df3e0c9474396da33865cefc626a12a9dc43df030935473a91c4ce471ed3ad |
| System | 13 |
| File | 13_interface/0x4366e5_EventMessageDialogProcedure.md |
| Status | written |
| Build order | 9 |
| Tracker | 1160 |
| Rules | UI U7.2 |
| Arguments | stdcall ret 0x10; dialog:u32@[ebp+8] (the Current Events window, dialog 10150); message:u32@[ebp+0xc] (the window message); wParam:u32@[ebp+0x10] (WM_COMMAND: command id in the lower 16 bits, also passed whole to EndDialog; WM_CTLCOLORSTATIC: the device context); lParam:u32@[ebp+0x14] (WM_INITDIALOG: the start entry of the message log; WM_CTLCOLORSTATIC: the control window) |
| Returns | i32@eax 1 for WM_ERASEBKGND, WM_INITDIALOG and every WM_COMMAND; for WM_CTLCOLORSTATIC the result of 0x43b177 (the label background brush); 0 for any other message |
| Reads | 0x4d2ad8:i32 message log index of the shown entry; 0x5720d8:i32 message log count; 0x571db8:i32 message log entries + 0 message number (16-byte entries); 0x47a8a2:ptr event message table + 2 handler (18-byte records from 0x47a8a0); 0x4ed500:u32 turn number; 0x47fa78:ptr local player record (+2 i8 race); 0x4dd8e0:u32 background tile bitmap; 0x481b6c:picture record of the Oolan's Advice boxes (its address is passed to 0x45a5fc); 0x47d325:text demo turn limit message (the address is passed only) |
| Writes | 0x4d2ad8:i32 message log index of the shown entry (the start entry at WM_INITDIALOG, then stepped on by OK and Cancel); 0x4d1ecc:u32 Events dialog handle (set at WM_INITDIALOG); 0x4d1ed0:u32 advisor clip tried in this opening of the dialog (0 at WM_INITDIALOG); 0x4d2ad4:u32 the shown message's picture window (0 at WM_INITDIALOG and whenever the dialog ends); the dialog's title 'Events for turn N' |
| Random | none |
| Calls | 0x43b1e0 DialogBackgroundErase; 0x43b177 DialogLabelBackgroundBrushChoose; 0x461e8c; 0x465aaf; 0x4364c0 EventMessageDialogEntryShow; 0x4659a7; 0x441339 DialogPlaceCenteredUpperThird; 0x436440 EventMessageIndexFindByNumber; indirect@0x436810; indirect@0x436881; 0x45a5fc MessageBoxShow; 0x4542a7 AdvisorClipWindowClose; 0x43b9d9 HelpDialogOpenAtEntry; 0x42a970 VideoClipPickBySpeakerAndSituation; 0x454851 AdvisorClipPlayInDialog |
| Called by | ptr in 0x436aaf; ptr in 0x43727e; export @EventDialog$qpvuiuil |
| Data | events.json#tables.event_messages; dialogs.json |
| Tests |  |

## What it does

The procedure of Current Events (dialog 10150): on WM_INITDIALOG it titles the box 'Events for turn N' (the turn number - 1) and shows the first entry from the start entry on that 0x4364c0 shows, or ends the box at once when none is shown, else places it (0x441339); OK runs the shown message's handler (unless the empty 0x436aa8) and shows the next entry, ending the box after the last; Cancel runs the shown message's handler only when it is the game-end handler 0x436d06 and then goes on to the remaining game-end entries in the same press before it ends the box (the movie of the first empties the log, 0x4544ce, so in practice none is left); Advice (command 9) opens the turn-limit box for message 96, else closes the advisor clip, opens help topic 8 and plays a random idle clip of the local race's advisor. It paints the background (WM_ERASEBKGND, 0x43b1e0) and chooses the label brush (WM_CTLCOLORSTATIC, 0x43b177).

## How it is used

Opened each turn by 0x43727e (start entry 0, over the main window) and again by the battle-report handler 0x436aaf after the Combat Report (start entry n + 1, over the active window), which this procedure calls through message 30's handler on OK; the handler table is the event message table's +2 field (0x47a8a2), whose handlers are 0x436aa8 EventMessageHandlerEmpty (skipped), 0x436aaf (message 30), 0x436b07 (46, 47), 0x436c04 (60), 0x436c85 (65) and 0x436d06 GameEndMessageHandler (92 to 94). Draw order, covering the callees: it draws nothing itself; each shown entry draws in 0x4364c0 (0x436521 while no clip was tried in this opening, then 0x43652a, then 0x42a9e8 in 0x42a970 for a random clip), and skipped entries draw nothing; on OK the handler's draws come first (0x436d06: the defeat or victory movie's clip pick and its playback; 0x436aaf: the Combat Report and the whole nested Events box; 0x436c04, 0x436c85 and 0x436b07: the research dialog and an idle clip pick), then the next shown entry's; on Cancel each game-end handler's draws come before the next game-end entry's draws in 0x4364c0; Advice on any message but 96 makes one draw (0x42a970 at 0x436921, 0x42a9e8); 0x45a5fc, 0x43b9d9, 0x454851 and 0x4542a7 draw none.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x80; push ebx; push esi; push edi     # local_0x80: 128-byte title text ; 0x4366e5-0x4366ed
u32 dialog = argument 1     # the Current Events window (dialog 10150) ; 0x4366ee
ptr entry_cell = 0x4d2ad8     # u32[0x4d2ad8] message log index of the shown entry ; 0x4366f1
u32 message = argument 2 ; 0x4366f6
# argument 3 is wParam, argument 4 is lParam
if message == 0x14     # WM_ERASEBKGND ; 0x4366f9-0x4366fc
{
    DialogBackgroundErase 0x43b1e0(dialog) ; 0x436716-0x436717
    return 1 ; 0x43671c-0x436721
}
if message == 0x110     # WM_INITDIALOG ; 0x4366fe-0x436703
{
    u32 shown = 0 ; 0x43673c
    u32[0x4d1ed0] advisor clip tried in this opening of the dialog = 0 ; 0x43673e-0x436740
    u32[0x4d2ad4] the shown message's picture window = 0 ; 0x436745-0x436747
    u32[0x4d1ecc] Events dialog handle = dialog ; 0x43674c
    sprintf 0x461e8c(address of title_text, 0x47d303 'Events for turn %d', u32[0x4ed500] turn number - 1)     # C runtime formatter, cdecl ; 0x436752-0x436767
    SetWindowTextA 0x465aaf(dialog, address of title_text) ; 0x43676a-0x43676f
    u32[entry_cell] = argument 4     # the start entry: 0 each turn, n + 1 from the battle-report handler 0x436aaf ; 0x436774-0x436777
    while i32[entry_cell] < i32[0x5720d8] message log count (signed)     # tested before each pass; the first test is jumped to ; 0x436779, 0x436790-0x436798
    {
        if EventMessageDialogEntryShow 0x4364c0(dialog, u32[entry_cell]) != 0 ; 0x43677b-0x436785
        {
            shown = 1 ; 0x436787
            break ; 0x43678c
        }
        u32[entry_cell] = u32[entry_cell] + 1 ; 0x43678e
    }
    if shown == 0 ; 0x43679a-0x43679c
    {
        EndDialog 0x4659a7(dialog, 0)     # no entry to show: the dialog closes before it is seen ; 0x43679e-0x4367a1
        u32[0x4d2ad4] = 0     # then on to return 1 ; 0x4367a6-0x4367ad
    }
    else
    {
        DialogPlaceCenteredUpperThird 0x441339(dialog) ; 0x4367af-0x4367b0
    }
    return 1 ; 0x4367b5-0x4367ba
}
if message == 0x111     # WM_COMMAND ; 0x436705-0x436706
{
    u16 command = trunc16(argument 3)     # the lower 16 bits of wParam ; 0x4367bf
    if command == 1     # OK ; 0x4367c3-0x4367c6
    {
        i32 record = EventMessageIndexFindByNumber 0x436440(i32[0x571db8 + u32[entry_cell] * 16])     # 0x571db8 message log entries (16 bytes) + 0 message number ; 0x4367e0-0x4367ec
        if u32[0x47a8a2 + record * 18] != 0x436aa8     # 0x47a8a2 event message table + 2 handler; 0x436aa8 EventMessageHandlerEmpty is skipped ; 0x4367f1-0x436801
        {
            call through u32[0x47a8a2 + record * 18](u32[entry_cell], dialog)     # handler(entry index, dialog window): 0x436aaf (message 30), 0x436b07 (46, 47), 0x436c04 (60), 0x436c85 (65) or 0x436d06 (92 to 94) ; 0x436803-0x436810
        }
        u32[entry_cell] = u32[entry_cell] + 1 ; 0x436812
        while i32[entry_cell] < i32[0x5720d8] (signed)     # tested before each pass; the first test is jumped to ; 0x436814, 0x436824-0x43682c
        {
            if EventMessageDialogEntryShow 0x4364c0(dialog, u32[entry_cell]) != 0, break ; 0x436816-0x436820
            u32[entry_cell] = u32[entry_cell] + 1 ; 0x436822
        }
        if i32[entry_cell] >= i32[0x5720d8] (signed)     # none left ; 0x43682e-0x436836
        {
            EndDialog 0x4659a7(dialog, argument 3) ; 0x43683c-0x436840
            u32[0x4d2ad4] = 0     # then on to return 1 ; 0x436845-0x43684c
        }
        return 1     # the next entry is shown and waits for a press ; 0x43693b-0x436940
    }
    if command == 2     # Cancel ; 0x4367c8-0x4367cb
    {
        run_game_end_handler: i32 record = EventMessageIndexFindByNumber 0x436440(i32[0x571db8 + u32[entry_cell] * 16]) ; 0x436851-0x43685d
        if u32[0x47a8a2 + record * 18] == 0x436d06     # GameEndMessageHandler only ; 0x436862-0x436872
        {
            call through u32[0x47a8a2 + record * 18](u32[entry_cell], dialog)     # always 0x436d06 here ; 0x436874-0x436881
        }
        u32[entry_cell] = u32[entry_cell] + 1 ; 0x436883
        while i32[entry_cell] < i32[0x5720d8] (signed)     # tested before each pass; the first test is jumped to ; 0x436885, 0x4368b6-0x4368be
        {
            record = EventMessageIndexFindByNumber 0x436440(i32[0x571db8 + u32[entry_cell] * 16]) ; 0x436887-0x436892
            if u32[0x47a8a2 + record * 18] == 0x436d06 ; 0x436897-0x4368a6
            {
                if EventMessageDialogEntryShow 0x4364c0(dialog, u32[entry_cell]) != 0, break ; 0x4368a8-0x4368b2
            }
            u32[entry_cell] = u32[entry_cell] + 1 ; 0x4368b4
        }
        if i32[entry_cell] < i32[0x5720d8] (signed), go to run_game_end_handler     # a game-end entry was shown: its handler runs at once, without waiting for a press ; 0x4368c0-0x4368c8
        EndDialog 0x4659a7(dialog, argument 3) ; 0x4368ca-0x4368ce
        u32[0x4d2ad4] = 0 ; 0x4368d3-0x4368d5
        return 1 ; 0x4368da, 0x43693b-0x436940
    }
    if command == 9     # Advice (the help button) ; 0x4367d1-0x4367d5
    {
        if i32[0x571db8 + u32[entry_cell] * 16] == 0x60     # message 96, the limited version's turn limit ; 0x4368dc-0x4368e8
        {
            MessageBoxShow 0x45a5fc(0x47d316 "Oolan's Advice", 0x47d325 'The demo you have been playing has reached its turn limit...', 4, 0, 0x481b6c)     # 0x481b6c picture record of the Oolan's Advice boxes ; 0x4368ea-0x4368fd
            return 1 ; 0x436902
        }
        AdvisorClipWindowClose 0x4542a7() ; 0x436904
        HelpDialogOpenAtEntry 0x43b9d9(dialog, 8, -1)     # help topic 8, Events ; 0x436909-0x43690e
        ptr clip = VideoClipPickBySpeakerAndSituation 0x42a970(sx8(i8[u32[0x47fa78] + 2]), 0, -1)     # 0x47fa78 local player record + 2 race; situation 0, a random idle clip: one draw ; 0x436913-0x436921
        if clip != 0 ; 0x436926-0x436928
        {
            AdvisorClipPlayInDialog 0x454851(dialog, sx8(i8[u32[0x47fa78] + 2]), clip) ; 0x43692a-0x436936
        }
        return 1 ; 0x43693b-0x436940
    }
    return 1     # any other command ; 0x4367db
}
if message == 0x138     # WM_CTLCOLORSTATIC ; 0x43670c-0x43670f
{
    return DialogLabelBackgroundBrushChoose 0x43b177(argument 3, argument 4, u32[0x4dd8e0] background tile bitmap) ; 0x436726-0x436737
}
return 0     # any other message: not handled ; 0x436711, 0x436942
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0x10 ; 0x436944-0x43694a
```
