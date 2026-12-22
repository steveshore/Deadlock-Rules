# 0x452e86 BattleReplayStart
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x452e86 |
| Name | BattleReplayStart |
| Range | 0x452e86-0x452f5a 212 sha256:b270b6bf234e84ca999e37657b0f2ef864ad8ddd1138ab9255d0bbfaaeb95906 |
| System | 15 |
| File | 15_sound_video/0x452e86_BattleReplayStart.md |
| Status | written |
| Build order | 19 |
| Tracker | 1835 |
| Rules | Assets: audio; F37.1; UI U3.2 |
| Arguments | stdcall ret 4; record:ptr@[ebp+8] (battle record of list 0x4d03c4, 0x68 bytes each; 0 does nothing) |
| Returns | none |
| Reads | record + 0x2 (ptr territory record of the battle); territory record + 0x1a (i16 territory number); 0x47fa9c:u32 view; 0x478014:i32 current territory number; 0x47faf0:u32 View Stats Bar; 0x57e84c:u32 replayed battle's place in the list (read back for 0x452e42 and 0x452de5); 0x4d03c4:ptr battle records (32 records of 0x68 bytes; the address is used as a number) |
| Writes | 0x57e84c:u32 replayed battle's place in the list (record - 0x4d03c4) / 0x68; 0x57e83c:u32 saved view; 0x57e840:u32 saved current territory number; 0x57e844:u32 saved View Stats Bar; 0x57e848:u32 replay frame counter = 0; 0x57e838:u32 battle paused flag = 0; 0x478f44:u32 watched battle replay flag = 1; 0x57e834:ptr replayed battle record; 0x47fa9c:u32 view = 2 (battle); 0x47faf0:u32 View Stats Bar = 2 (stats bar parts 1 to 4 not drawn); 0x478014:i32 current territory number = the battle's territory |
| Random | none |
| Calls | 0x4542a7 AdvisorClipWindowClose; 0x44c8c2 BattleReplayPauseButtonAndMapToggleReset; 0x44c7df ToolbarAllListsButtonsEnable; 0x452e42 BattleReplayPreviousBattleFind; 0x44c867 ToolbarBattleButtonsDisableByIdentifier; 0x452de5 BattleReplayNextBattleFind; 0x42f7fc BattleReplayFieldAndUnitsReset; 0x4253ce MapAreaLayOutAgainAndRedraw; 0x44f557 MusicCombatModeStart; 0x452815 SoundEffectBattleCries |
| Called by | 0x4357dc CombatReportCommand; 0x452ff6 BattleReplayAgainButton; 0x453072 BattleReplayPreviousButton; 0x45309f BattleReplayNextButton |
| Data | none |
| Tests |  |

## What it does

Starts the replay of one battle of the Combat Report: saves the view, the current territory and the stats bar setting, closes the advisor box, resets the battle toolbar (Previous and Next disabled when there is no battle that way), resets the field from the record, switches to the battle view on the battle's territory, lays out the window, sets the combat music and plays the battle cries.

## How it is used

Called by the Combat Report 0x4357dc (twice) and by the battle toolbar's Replay 0x452ff6, Previous 0x453072 and Next 0x45309f, which first end the current replay (0x452f5a). Draws: none of its own; its callees draw from the first generator in this order: the window layout 0x4253ce (its field build 0x44b346: first the picture 0x44aed7, in the order its file gives, then the battle sprites' scripts 0x421ac3(1), one first-generator draw per random script entry, 0x421d17, in list order), then the battle cries 0x452815 (two draws, then one pitch draw in 0x44edba per Berserk unit); 0x42f7fc only sets the battle seed 0x4d1864 from the record, and 0x44f557 draws nothing (the combat track is picked later by 0x44f5a3).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                           ; 0x452e86-0x452e89
ptr record = argument 1     # battle record of list 0x4d03c4 to replay ; 0x452e8a
if record == 0, return     # jumps to the frame exit             ; 0x452e8d-0x452e8f
u32[0x57e84c] = (record - 0x4d03c4) / 0x68     # replayed battle's place in the list; signed division rounds toward zero, quotient kept ; 0x452e95-0x452ea5
u32[0x57e83c] = u32[0x47fa9c]     # saved view                   ; 0x452eaa-0x452eaf
u32[0x57e840] = u32[0x478014]     # saved current territory number ; 0x452eb4-0x452eb9
u32[0x57e844] = u32[0x47faf0]     # saved View Stats Bar setting ; 0x452ebe-0x452ec3
u32[0x57e848] = 0     # replay frame counter                     ; 0x452ec8-0x452eca
u32[0x57e838] = 0     # battle paused flag                       ; 0x452ecf-0x452ed1
AdvisorClipWindowClose 0x4542a7()                                ; 0x452ed6
BattleReplayPauseButtonAndMapToggleReset 0x44c8c2()     # units mode (0x47fa98 = 0) and the Pause Battle button shown released ; 0x452edb
ToolbarAllListsButtonsEnable 0x44c7df()     # enable every button of the three toolbars ; 0x452ee0
if BattleReplayPreviousBattleFind 0x452e42(u32[0x57e84c]) == -1     # previous watchable battle's place: none ; 0x452ee5-0x452ef1
    ToolbarBattleButtonsDisableByIdentifier 0x44c867(1)     # disable Previous Battle ; 0x452ef3-0x452ef5
end
if BattleReplayNextBattleFind 0x452de5(u32[0x57e84c]) == -1     # next watchable battle's place: none ; 0x452efa-0x452f06
    ToolbarBattleButtonsDisableByIdentifier 0x44c867(2)     # disable Next Battle ; 0x452f08-0x452f0a
end
u32[0x478f44] = 1     # watched battle replay flag               ; 0x452f0f
BattleReplayFieldAndUnitsReset 0x42f7fc(record)     # replay field reset from the record (battle seed, units, buildings) ; 0x452f19-0x452f1a
u32[0x57e834] = record     # replayed battle record              ; 0x452f1f
u32[0x47fa9c] = 2     # view: battle                             ; 0x452f25
u32[0x47faf0] = 2     # View Stats Bar: 2, not 0, so stats bar parts 1 to 4 are not drawn (UI U2.4) ; 0x452f2f
u32[0x478014] = sx16(i16[u32[record + 0x2] + 0x1a])     # current territory number: the battle territory's number ; 0x452f39-0x452f40
MapAreaLayOutAgainAndRedraw 0x4253ce()     # window layout, which builds the battle field ; 0x452f45
MusicCombatModeStart 0x44f557()     # music mode: combat ; 0x452f4a
SoundEffectBattleCries 0x452815(record)     # battle cries                         ; 0x452f4f-0x452f50
frame pop ebx; pop ebp; ret 4                                    ; 0x452f55-0x452f57
```
