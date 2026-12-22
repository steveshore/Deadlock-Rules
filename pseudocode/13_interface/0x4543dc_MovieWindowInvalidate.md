# 0x4543dc MovieWindowInvalidate
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4543dc |
| Name | MovieWindowInvalidate |
| Range | 0x4543dc-0x454402 38 sha256:baf362bd6c07134bc74f3d455cbada86de46338e0493f5acc60d8256c60810d2 |
| System | 13 |
| File | 13_interface/0x4543dc_MovieWindowInvalidate.md |
| Status | written |
| Build order | 0 |
| Tracker | 1868 |
| Rules | UI U9.3 |
| Arguments | cdecl, none |
| Returns | none |
| Reads | 0x4a75fc:u32 pop-up or dialog movie window (0 or -1: none) |
| Writes | none |
| Random | none |
| Calls | 0x465929 |
| Called by | 0x424174 PlayerTurnBoxesDraw; 0x4242c8 StatsBarResearchDraw; 0x4245b5 StatsBarMoraleDraw; 0x4247b3 StatsBarProductionDraw; 0x425168 MapAreaRedraw; 0x42521a WorldMapViewSatellitePanelRefresh; 0x425287 StatsBarProductionRedraw; 0x4252f4 StatsBarMoraleRedraw; 0x425361 StatsBarResearchRedraw; 0x4253ce MapAreaLayOutAgainAndRedraw; 0x4444a4 MainWindowPaletteRealizeAndRedraw; 0x44ab03 SettlementViewAnimationTick; 0x452f95 BattleReplayFrameStep; 0x453013 BattleReplayRunToEndButton |
| Data | none |
| Tests |  |

## What it does

Marks the whole client area of the movie window 0x4a75fc for repainting, without erasing, when that window exists (the handle is not 0 and not -1).

## How it is used

Run after the main window, the stats bar parts and the battle replay are drawn, so that a movie window over them is repainted.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x4543dc-0x4543dd
if u32[0x4a75fc] movie_window != 0 and u32[0x4a75fc] != -1     # 0 or -1: no movie window ; 0x4543df-0x4543ef
    InvalidateRect 0x465929(u32[0x4a75fc], 0, 0)     # the whole client area, background not erased ; 0x4543f1-0x4543fb
end
frame pop ebp; ret                                               ; 0x454400-0x454401
```
