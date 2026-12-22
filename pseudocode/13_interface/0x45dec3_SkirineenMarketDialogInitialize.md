# 0x45dec3 SkirineenMarketDialogInitialize
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45dec3 |
| Name | SkirineenMarketDialogInitialize |
| Range | 0x45dec3-0x45df90 205 sha256:174f60f4262caa552591145cdd139f5423910b558b23d295d44fa1ef3f6790f2 |
| System | 13 |
| File | 13_interface/0x45dec3_SkirineenMarketDialogInitialize.md |
| Status | written |
| Build order | 11 |
| Tracker | 2041 |
| Rules | Black market; Assets: Videos |
| Arguments | stdcall ret 8; dialog:u32@[ebp+8] (window of the black market dialog 13000 Choose Your Poison); opened_by_itself:u32@[ebp+0xc] (lParam of WM_INITDIALOG, the initialization parameter of DialogBoxParamA: 1 from the automatic visit 0x42b445 (pushed at 0x42b46a), 0 from the player's command 0x4359ac (pushed at 0x4359bb)) |
| Returns | none (eax holds the result of 0x441339; the procedure 0x45df90 returns 1 itself) |
| Reads | 0x479338:u32 version limits routine (called with key 3: 10 in the full version 0x42fdf4, 3 in the limited one 0x42fd99; also compared with 0x42fdf4); 0x57f640:u32 clip record of the black market dialog (as just written, passed to 0x454851) |
| Writes | 0x57f63c:u32 purchase-made flag of the market visit = 0 (set to 1 at 0x4278fa, 0x427ef3 and 0x45dd3d; nothing reads it); 0x57f638:u32 window of the black market dialog (13000) = argument 1; 0x57f640:u32 clip record of the black market dialog = the clip 0x42a970 picked (0 when none; also set by the commands 0x45dd65); through callees: the next-visit turn 0x478eb4 (0x42b445(1)) |
| Random | none |
| Calls | 0x45417a MovieAndAdvisorClipWindowsClose; 0x42a970 VideoClipPickBySpeakerAndSituation; 0x454851 AdvisorClipPlayInDialog; indirect@0x45df2a; 0x465a61; 0x4659ad; 0x4659c5; 0x42b445 SkirineenVisitCheckAndSchedule; 0x441339 DialogPlaceCenteredUpperThird |
| Called by | 0x45df90 SkirineenMarketDialogProcedure |
| Data | dialogs.json; audio_video.json#tables.clip_picks |
| Tests |  |

## What it does

The black market dialog's (13000 Choose Your Poison) WM_INITDIALOG step: clears the purchase-made flag 0x57f63c, keeps the dialog window in 0x57f638, closes any movie and advisor clip window (0x45417a), picks a random Skirineen clip, situation 3 when the market opened by itself and 7 when the player opened it (0x42a970), and plays it in the dialog's advisor box (0x454851); then disables Purchase Technology (12) and Purchase Arms (13) unless version key 3 is 10, destroys frame 60 and the CD note 61 in the full version, sets the next-visit turn (0x42b445(1)) and centers the dialog in the upper third (0x441339).

## How it is used

Called only by the dialog procedure 0x45df90 for WM_INITDIALOG (at 0x45dfb2) with the dialog and its lParam: 1 when the market opens by itself at the start of the local player's orders (0x42b445 mode 0, DialogBoxParamA at 0x42b482), 0 when the player opens it (0x4359ac: Diplomacy: Contact Skirineen, command 310, F8, the toolbar button). Draw order (first generator 0x440696, all through callees; this routine has no draw site): one draw in the clip picker 0x42a970 (at 0x42a9e8, made only when the Skirineen range of the situation is not empty), then one draw in 0x42b445(1) at 0x42b4e0 (the next-visit turn); 0x45417a, 0x454851, the version routine and 0x441339 draw nothing (the clip, once it plays, draws later in the advisor window's idle loop 0x4539a6, not in this call).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                       ; 0x45dec3-0x45dec6
u32 dialog = argument 1     # the black market dialog 13000 Choose Your Poison ; 0x45dec7
u32[0x57f63c] purchase_made_flag = 0     # nothing reads it     ; 0x45deca-0x45decc
u32[0x57f638] black_market_dialog_window = dialog                ; 0x45ded1
MovieAndAdvisorClipWindowsClose 0x45417a()                       ; 0x45ded7
if argument 2 opened_by_itself != 0     # lParam of WM_INITDIALOG: 1 from the automatic visit 0x42b445, 0 from the player's command 0x4359ac ; 0x45dedc-0x45dee0
    ptr clip = VideoClipPickBySpeakerAndSituation 0x42a970(7, 3, -1)     # Skirineen, situation 3, a random clip of the range ; 0x45dee2-0x45dee8
    u32[0x57f640] black_market_clip = clip                       ; 0x45deed
    if clip != 0, AdvisorClipPlayInDialog 0x454851(dialog, 7, u32[0x57f640] black_market_clip)     # then past the else branch ; 0x45def2-0x45df04
else
    clip = VideoClipPickBySpeakerAndSituation 0x42a970(7, 7, -1)     # Skirineen, situation 7, a random clip of the range ; 0x45df06-0x45df0c
    u32[0x57f640] black_market_clip = clip                       ; 0x45df11
    if clip != 0, AdvisorClipPlayInDialog 0x454851(dialog, 7, u32[0x57f640] black_market_clip) ; 0x45df16-0x45df23
end
i32 technology_level_limit = call through u32[0x479338](3)     # version limits routine, key 3 (stdcall ret 4): 10 in the full version 0x42fdf4, 3 in the limited one 0x42fd99 ; 0x45df28-0x45df2a
if technology_level_limit != 0xa                                 ; 0x45df30-0x45df33
    EnableWindow 0x4659ad(GetDlgItem 0x465a61(dialog, 12), 0)     # disable Purchase Technology... ; 0x45df35-0x45df40
    EnableWindow 0x4659ad(GetDlgItem 0x465a61(dialog, 13), 0)     # disable Purchase Arms... ; 0x45df45-0x45df50
end
if u32[0x479338] == 0x42fdf4     # the full version's limits routine ; 0x45df55-0x45df60
    DestroyWindow 0x4659c5(GetDlgItem 0x465a61(dialog, 0x3c))     # frame 60 ; 0x45df62-0x45df6b
    DestroyWindow 0x4659c5(GetDlgItem 0x465a61(dialog, 0x3d))     # text 61, the SPECIAL NOTE about the non-demo CD ; 0x45df70-0x45df79
end
SkirineenVisitCheckAndSchedule 0x42b445(1)     # 1: only set the next-visit turn 0x478eb4 ; 0x45df7e-0x45df80
DialogPlaceCenteredUpperThird 0x441339(dialog)                   ; 0x45df85-0x45df86
frame pop ebx; pop ebp; ret 8     # eax holds the result of 0x441339; 0x45df90 does not read it ; 0x45df8b-0x45df8d
```
