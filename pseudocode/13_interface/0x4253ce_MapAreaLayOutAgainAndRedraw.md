# 0x4253ce MapAreaLayOutAgainAndRedraw
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4253ce |
| Name | MapAreaLayOutAgainAndRedraw |
| Range | 0x4253ce-0x42545f 145 sha256:9d0ac2f49a0438396de9d950985dcd8482a72ab974f1f83270d39668f2b8526a |
| System | 13 |
| File | 13_interface/0x4253ce_MapAreaLayOutAgainAndRedraw.md |
| Status | written |
| Build order | 18 |
| Tracker | 830;183 |
| Rules |  + F37.12 |
| Arguments | cdecl; none |
| Returns | none (eax is left as 0x4543dc returned it) |
| Reads | 0x47faf0:u32 View Stats Bar setting (0 shown, 1 hidden by Space, 2 battle replay; passed to 0x424d2f, and the stats-bar parts are drawn only when 0); 0x47fa9c:u32 view (0 world, 1 settlement, 2 battle replay); 0x47faf4:u32 isometric world view switch (0 top-down 0x431c82, else isometric 0x432dfc); 0x4dd8cc:u32 map-area window handle (class XenoBackground) |
| Writes | none (through its callees: the pointer picture record, the scroll bars and their sizes, the layout of the view and of the stats-bar parts, surface 1, and through 0x4247b3 and 0x4242c8 the local colony's summary side effects) |
| Random | none |
| Calls | 0x430a1d PointerPictureRemove; 0x424ac7 MapAreaScrollBarsRemove; 0x424d2f MapAreaLayoutForCurrentView; 0x439f66 ScreenSurfaceSelectAsCurrent; 0x431c82 WorldMapViewTopDownDraw; 0x432dfc WorldMapViewIsometricDraw; 0x44a66f SettlementViewDraw; 0x44bb65 WorldMapViewSatellitePanelDraw; 0x4247b3 StatsBarProductionDraw; 0x4245b5 StatsBarMoraleDraw; 0x4242c8 StatsBarResearchDraw; 0x424b10 MapAreaScrollBarsMake; 0x424174 PlayerTurnBoxesDraw; 0x465929; 0x4543dc MovieWindowInvalidate |
| Called by | 0x410565 NetworkLoadSavedGameAndClaimColony; 0x4250d5 StatsBarShowToggleCommand; 0x4250ef MapAreaViewSizeIncreaseCommand; 0x425111 MapAreaViewSizeDecreaseCommand; 0x4256bd MapAreaWindowSizeChanged; 0x4357dc CombatReportCommand; 0x435b07 WorldMapViewTopDownToggleCommand; 0x435b18 WorldAndSettlementViewSwitch; 0x441d98 ColonyLeavesGameApply; 0x442dd1 MainRoutineAndTurnLoop; 0x452e86 BattleReplayStart; 0x45318c ColonyEliminationRemoveEverything |
| Data | none |
| Tests |  |

## What it does

Lays the map-area window out again and redraws all of it: drops the pointer picture without its drop routine (0x430a1d), destroys the scroll bars (0x424ac7), lays the area out for the current view with the View Stats Bar setting (0x424d2f), selects surface 1 and draws the view (0x4253ed-0x42541d: view 0 top-down 0x431c82 or isometric 0x432dfc by 0x47faf4; any other view 0x44a66f, the test for view 2 leading to the same call), then, only while 0x47faf0 is 0 (0x425422), the Satellite Map panel 0x44bb65 and the Production 0x4247b3, Morale 0x4245b5 and Research 0x4242c8 parts; last the scroll bars (0x424b10), the network turn-done boxes (0x424174), an invalidation of the whole window without erasing and the movie window repaint (0x4543dc).

## How it is used

Called after anything that changes the map area's layout: the map-area window's resize (0x4256bd at 0x4256d7), View Stats Bar (0x4250d5 at 0x4250e8, after 0x47faf0 ^= 1; not in the battle view), the view size steps (0x4250ef raises 0x478020 to at most 4, 0x425111 lowers it to at least 2, each relaying out even at the limit; not in the battle view), Top-down World (0x435b07, after 0x47faf4 ^= 1), Zoom In or Out (0x435b18, after 0x47802c = 1, 0x430a1d and view ^= 1; 0x47802c is cleared after), play start (0x442dd1 at 0x443131, before UpdateWindow), a network saved game loaded and claimed (0x410565 at 0x410647), a colony leaving the game (0x441d98) or eliminated (0x45318c), the battle replay start (0x452e86 at 0x452f45, after view 2 and 0x47faf0 = 2, so building the field) and the Combat Report 0x4357dc (0x4358e2, 0x43592c after a replay it started has ended; 0x435933 when it closes otherwise). It has no draw site of its own. Draw order, by view: settlement view (1): the first-generator draws of 0x424d2f > 0x44b0d5 in that routine's order (the picture 0x44aed7 > 0x449bd3 with 0x448f63, 0x4496e9 and the music tick 0x44e7fa > 0x44f5a3; the moving sprites 0x44ac60; the ambience 0x44f431 when the shown territory changed), then, with the stats bar shown, 0x4247b3 > ColonySummaryBuild 0x43f4b5 > 0x43f3b8 ColonySummaryAddTerritory > 0x42a312 (territory production only as a forecast, second argument 0, passes 1 and 2), which skips its only draw, the Art roll at 0x42a497 (RandomBelowLimit 0x440678, second generator; skipped at 0x42a47c), so that path draws no random number, then the same path again through 0x4242c8, which draws none either; battle replay view (2): the draws of 0x424d2f > 0x44b346 (the picture 0x44aed7, then the battle sprites' scripts 0x421ac3(1)), and no stats-bar part (0x47faf0 is 2); world view (0): 0x424d2f draws nothing, the isometric drawing 0x432dfc calls the sound tick 0x44e7fa every fourth run of diamonds, whose music tick 0x44f5a3 makes at most one first-generator draw per call, the top-down drawing 0x431c82 draws nothing, then the two stats-bar parts as in the settlement view. 0x430a1d, 0x424ac7, 0x439f66, 0x44a66f, 0x44bb65, 0x4245b5, 0x424b10, 0x424174 and 0x4543dc draw nothing.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x4253ce-0x4253cf
PointerPictureRemove 0x430a1d()     # puts back what lay under the pointer picture and clears it, without its drop routine ; 0x4253d1
MapAreaScrollBarsRemove 0x424ac7()     # destroys both scroll bars and clears their sizes 0x478024, 0x478028 ; 0x4253d6
MapAreaLayoutForCurrentView 0x424d2f(u32[0x47faf0])     # View Stats Bar setting: 0 shown, 1 hidden, 2 battle replay ; 0x4253db-0x4253e1
ScreenSurfaceSelectAsCurrent 0x439f66(1)     # surface 1, the map area; drawing clip box = the whole surface ; 0x4253e6-0x4253e8
if u32[0x47fa9c] == 0     # view: 0 world, 1 settlement, 2 battle replay ; 0x4253ed-0x4253f4
    if u32[0x47faf4] == 0     # isometric world view switch: 0 top-down ; 0x4253f6-0x4253fd
        WorldMapViewTopDownDraw 0x431c82()     # then jumps to 0x425422 ; 0x4253ff-0x425404
    else
        WorldMapViewIsometricDraw 0x432dfc()     # then jumps to 0x425422 ; 0x425406-0x42540b
    end
else
    if u32[0x47fa9c] == 2     # battle replay view ; 0x42540d-0x425414
        SettlementViewDraw 0x44a66f()     # then jumps to 0x425422 ; 0x425416-0x42541b
    else
        SettlementViewDraw 0x44a66f()     # the settlement view (1) or any other value: the same call as for view 2 ; 0x42541d
    end
end
if u32[0x47faf0] == 0     # View Stats Bar setting 0: the stats bar is shown ; 0x425422-0x425429
    WorldMapViewSatellitePanelDraw 0x44bb65()     # part 1, the Satellite Map ; 0x42542b
    StatsBarProductionDraw 0x4247b3()     # part 4 ; 0x425430
    StatsBarMoraleDraw 0x4245b5()     # part 2 ; 0x425435
    StatsBarResearchDraw 0x4242c8()     # part 3 ; 0x42543a
end
MapAreaScrollBarsMake 0x424b10()     # makes each bar whose size the layout set, with its range and thumb ; 0x42543f
PlayerTurnBoxesDraw 0x424174()     # network games only: the players' turn-done boxes ; 0x425444
InvalidateRect 0x465929(u32[0x4dd8cc], 0, 0)     # the whole map-area window, no erase ; 0x425449-0x425453
MovieWindowInvalidate 0x4543dc()     # repaint the movie window 0x4a75fc when it is open ; 0x425458
frame pop ebp; ret                                               ; 0x42545d-0x42545e
```
