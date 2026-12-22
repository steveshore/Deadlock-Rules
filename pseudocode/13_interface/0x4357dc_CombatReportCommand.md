# 0x4357dc CombatReportCommand
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4357dc |
| Name | CombatReportCommand |
| Range | 0x4357dc-0x435959 381 sha256:672099f7af1209ce63ccb3a74bff54defaf650b887022a7945c0a9a4978bb507 |
| System | 13 |
| File | 13_interface/0x4357dc_CombatReportCommand.md |
| Status | written |
| Build order | 20 |
| Tracker | 1130 |
| Rules | F37.6; F37.1; UI U3.2 + Formulas 21; F37.2 |
| Arguments | cdecl, no arguments read |
| Returns | none (eax holds what the last call left; no caller reads it) |
| Reads | 0x47fa9c:u32 view (0 world, 1 settlement, 2 battle); 0x4d1d14:u32 developer see-all switch; 0x4d03c4:ptr battle records (32 records of 0x68 bytes; the address is used as a number: the first record, taken with the see-all switch on); 0x4f2aec:ptr territory record 1 (records of 0x6ce bytes from 0x4f241e; the address is stepped by 0x6ce with the territory number and never read); 0x47fb68:i16 territory count; 0x47fa78:ptr local player record, + 0 (i8 player number); 0x4a15cc:ptr text 'Good News'; 0x4a15d0:ptr text 'There aren't any battles to watch this turn.'; 0x481b5c:address message box picture record, frame 8 of table 0x481adc (address passed only); 0x4dd8bc:u32 program instance handle; 0x4dd8c4:u32 main window; 0x47fa84:u32 lowMem (DEBUG.TXT label), the low memory setting; 0x4af4d4:i32 picked territory of the territory-picker dialogs; 0x4dd918:u32 quit flag |
| Writes | 0x4af4d8:u32 Combat Report picker flag (1 while the picker is open, then 0; the picker's map draw 0x45ed10 uses overview map mode 2 while it is set) |
| Random | none |
| Calls | 0x42f6c7 BattleRecordOfTerritoryWatchableByPlayer; 0x465ab5; 0x43576f MenuBarGrayAllButMap; 0x44ce22 SpriteSetFreeAll; 0x452e86 BattleReplayStart; 0x4411b8 WaitLoopMessagePump; 0x43bb8c SpriteSetControlPhaseLoad; 0x43ba6c SpriteSetSettlementPhaseLoad; 0x4357a8 MenuBarEnableAll; 0x4253ce MapAreaLayOutAgainAndRedraw; 0x45a5fc MessageBoxShow |
| Called by | 0x436aaf EventMessageHandlerBattleReport; 0x444b09 MainWindowCommand; ptr@0x480d70; ptr@0x481190 |
| Data | dialogs.json; strings.json#tables.string_pointers; sprite_groups.json#group_014_frames |
| Tests |  |

## What it does

Reports: Combat Report (F2; spec F37.6, Formulas 21): does nothing in the battle view; finds the battle to replay (with the developer see-all switch on the first record of the turn's battle list, else the battle of the lowest-numbered territory, from 1, that the local player can watch), and with none and the switch off shows the 'Good News' box "There aren't any battles to watch this turn."; otherwise it opens the territory picker (template 9875, procedure 0x457f11). View Combat (result 1) replays the battle found before the picker opened and a double-click (0x1a0a) the picked territory's battle: menus but Map grayed, every sprite set freed when lowMem is set, BattleReplayStart 0x452e86, then the message pump 0x4411b8 until the quit flag 0x4dd918 is set or the view is no longer 2 (tests 0x43590b, 0x435914 and 0x4358c1, 0x4358ca), then the Control Phase and Settlement Phase sprite sets loaded, the menus enabled and the map area laid out again (0x4253ce); any other result only lays the map area out again.

## How it is used

Reached by command 801 (Reports: Combat Report, F2) through the command switch 0x444b09 (call at 0x444fed), by the Combat Report button of the world toolbar (list 0x480c84, routine pointer at 0x480d70) and of the settlement toolbar (list 0x4810a4, pointer at 0x481190), and by the Events box's battle-report handler 0x436aaf (message 30, call at 0x436ad1), which first closes the advisor clip and the Events box; the battle toolbar has no Combat Report button. The replay runs inside this routine: the battle toolbar's Exit Battle Report 0x452f5a (or Previous or Next finding no battle) puts the saved view back, and the pump loop then ends. Draw order: it draws nothing itself. On a replay path: first BattleReplayStart 0x452e86 (its relayout 0x4253ce in the battle view: 0x424d2f > 0x44b346, the picture 0x44aed7 and the battle sprites' scripts 0x421ac3(1), one first-generator draw per random script entry, 0x421d17, in list order; then the battle cries 0x452815: two first-generator draws, then one pitch draw in 0x44edba per Berserk unit); then whatever the messages handed on by the pump 0x4411b8 run (the 66-millisecond timer step 0x444445 with the copy check 0x42fe65, spec .496108, the replay frames 0x452f95, the battle toolbar's buttons, each with the draws its own file gives; which come depends on play); the sprite set loads and the menu calls draw nothing; last the relayout 0x4253ce in the view put back: in the settlement view (1) the first-generator draws of 0x424d2f > 0x44b0d5 (the picture 0x44aed7 > 0x449bd3 with 0x448f63, the music tick 0x44e7fa > 0x44f5a3), in the world view (0) the isometric drawing 0x432dfc > 0x44e7fa > 0x44f5a3 (at most one first-generator draw per call; the top-down drawing draws nothing), then, in either view while the stats bar is shown (0x47faf0 = 0), 0x4247b3 and 0x4242c8 > ColonySummaryBuild 0x43f4b5 > 0x43f3b8 > TerritoryProductionBarsApply 0x42a312, only as a forecast (second argument 0), which skips its only draw, the Art roll at 0x42a497 (RandomBelowLimit 0x440678, second generator; skipped at 0x42a47c), so that path draws no random number, and in the battle view (2, when the loop ended on the quit flag) the draws of 0x424d2f > 0x44b346. On any other picker result only that last relayout runs; on the no-battle path only the message box 0x45a5fc, which draws nothing of its own. The modal loops of the picker and the message box also pass timer messages on, so the main window's timer step GameTimerStep 0x444445 can run, with the draws its file gives in order (movie tick, music tick, received commands, then the copy check 0x42fe65 from turn 20).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi     ; 0x4357dc-0x4357e1
if u32[0x47fa9c] view == 2, return     # in the battle view (a replay is running) F2 and the button do nothing; jumps to the frame exit ; 0x4357e2-0x4357e9
ptr battle_record = 0                                            ; 0x4357ef
if u32[0x4d1d14] developer_see_all != 0                          ; 0x4357f1-0x4357f8
    battle_record = 0x4d03c4     # the first record of the turn's battle list, whether or not the turn had a battle; jumps past the territory walk ; 0x4357fa-0x4357ff
else
    i32 territory_number = 1     # territory 0 has no land       ; 0x435801
    ptr territory = 0x4f2aec     # territory record 1; stepped with the number but never read ; 0x435806
    while territory_number <= sx16(i16[0x47fb68]) territory_count (signed)     # tested before each pass: the first jump goes to the test ; 0x43580b, 0x435829-0x435832
        battle_record = BattleRecordOfTerritoryWatchableByPlayer 0x42f6c7(territory_number, sx8(i8[u32[0x47fa78] local_player_record + 0]) local player number) ; 0x43580d-0x43581c
        if battle_record != 0, break     # the battle of the lowest-numbered territory the local player can watch ; 0x43581e-0x435820
        territory_number = territory_number + 1                  ; 0x435822
        territory = territory + 0x6ce                            ; 0x435823
    end
end
if battle_record == 0 and u32[0x4d1d14] developer_see_all == 0     # no battle to watch this turn ; 0x435834-0x43583f
    MessageBoxShow 0x45a5fc(u32[0x4a15cc] 'Good News', u32[0x4a15d0] "There aren't any battles to watch this turn.", 4 (buttons: template 10402), 0 (no help entry), 0x481b5c (picture: frame 8 of table 0x481adc)) ; 0x43593a-0x43594f
    return     # the call falls through to the frame exit         ; 0x435954
end
u32[0x4af4d8] combat_report_picker_flag = 1     # the picker's map draw 0x45ed10 uses overview map mode 2 while it is set ; 0x435845
i32 result = DialogBoxParamA 0x465ab5(u32[0x4dd8bc] program_instance, 0x2693 (template 9875), u32[0x4dd8c4] main_window, CombatReportPickerDialogProcedure 0x457f11, 0) ; 0x43584f-0x435867
u32[0x4af4d8] combat_report_picker_flag = 0                      ; 0x43586c-0x43586e
if result == 1     # View Combat: replays the battle found above, not the territory picked ; 0x435874-0x435875
    MenuBarGrayAllButMap 0x43576f()                              ; 0x4358e9
    if u32[0x47fa84] low_memory_setting != 0, SpriteSetFreeAll 0x44ce22(1) ; 0x4358ee-0x4358f9
    BattleReplayStart 0x452e86(battle_record)     # view becomes 2 ; 0x4358fe-0x4358ff
    while u32[0x4dd918] quit_flag == 0 and u32[0x47fa9c] view == 2     # tested before each pass: the first jump goes to the test ; 0x435904, 0x43590b-0x43591b
        WaitLoopMessagePump 0x4411b8()     # the toolbar's Exit Battle Report 0x452f5a, or Previous or Next finding no battle, puts the saved view back ; 0x435906
    end
    SpriteSetControlPhaseLoad 0x43bb8c()                         ; 0x43591d
    SpriteSetSettlementPhaseLoad 0x43ba6c()                      ; 0x435922
    MenuBarEnableAll 0x4357a8()                                  ; 0x435927
    MapAreaLayOutAgainAndRedraw 0x4253ce()     # then jumps to the frame exit ; 0x43592c-0x435931
else if result == 0x1a0a     # a double-click on the picker's map; result 2 is tested first (0x435877-0x435878) and goes to the relayout below ; 0x435877-0x435883
    MenuBarGrayAllButMap 0x43576f()                              ; 0x435889
    if u32[0x47fa84] low_memory_setting != 0, SpriteSetFreeAll 0x44ce22(1) ; 0x43588e-0x435899
    battle_record = BattleRecordOfTerritoryWatchableByPlayer 0x42f6c7(i32[0x4af4d4] picked_territory, sx8(i8[u32[0x47fa78] local_player_record + 0]) local player number) ; 0x43589e-0x4358b2
    BattleReplayStart 0x452e86(battle_record)     # a record of 0 does nothing and the view stays as it was ; 0x4358b4-0x4358b5
    while u32[0x4dd918] quit_flag == 0 and u32[0x47fa9c] view == 2     # tested before each pass: the first jump goes to the test ; 0x4358ba, 0x4358c1-0x4358d1
        WaitLoopMessagePump 0x4411b8()                           ; 0x4358bc
    end
    SpriteSetControlPhaseLoad 0x43bb8c()                         ; 0x4358d3
    SpriteSetSettlementPhaseLoad 0x43ba6c()                      ; 0x4358d8
    MenuBarEnableAll 0x4357a8()                                  ; 0x4358dd
    MapAreaLayOutAgainAndRedraw 0x4253ce()     # then jumps to the frame exit ; 0x4358e2-0x4358e7
else
    # Cancel and the picker with no territory to pick (-1), result 2, and any other result
    MapAreaLayOutAgainAndRedraw 0x4253ce()     # then jumps to the frame exit ; 0x435933-0x435938
end
frame pop edi; pop esi; pop ebx; pop ebp; ret                    ; 0x435954-0x435958
```
