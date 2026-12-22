# 0x4542a7 AdvisorClipWindowClose
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4542a7 |
| Name | AdvisorClipWindowClose |
| Range | 0x4542a7-0x4542ec 69 sha256:1b2bcaff4ef660c241c5cd68e977387415ba1941f0e63dc1cf5e4ce66f5cf959 |
| System | 15 |
| File | 15_sound_video/0x4542a7_AdvisorClipWindowClose.md |
| Status | written |
| Build order | 0 |
| Tracker | 1866 |
| Rules | Assets: Videos |
| Arguments | cdecl; none |
| Returns | none |
| Reads | 0x4a75f8:u32 advisor box window (0 or -1: none); 0x4dd8c4:u32 main window |
| Writes | none |
| Random | none |
| Calls | 0x4659c5; 0x465929; 0x465a13 |
| Called by | 0x427824 SkirineenTechnologyDialogCommand; 0x4366e5 EventMessageDialogProcedure; 0x436aaf EventMessageHandlerBattleReport; 0x436b07 EventMessageHandlerTechnologyResults; 0x436c04 EventMessageHandlerArtifactTechnology; 0x436c85 EventMessageHandlerDefectorTechnology; 0x4444d1 MouseModeCancelAndMoviesClose; 0x44d44d TutorialMessageShow; 0x452e86 BattleReplayStart; 0x45417a MovieAndAdvisorClipWindowsClose; 0x454473 MovieVictoryOrDefeatPlay; 0x45af0f ResearchDialogCommand; 0x45dd65 SkirineenMarketDialogCommand |
| Data | audio_video.json#tables.video_cells |
| Tests |  |

## What it does

When the advisor box window 0x4a75f8 exists (not 0 and not -1) it destroys it, which closes its movie and sets 0x4a75f8 back to -1 through the window's WM_DESTROY handler 0x453b46, and then, when the main window exists, invalidates and redraws the main window.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x4542a7-0x4542a8
if u32[0x4a75f8] != 0 and u32[0x4a75f8] != -1     # 0x4a75f8 advisor box window: 0 or -1 is none ; 0x4542aa-0x4542ba
    DestroyWindow 0x4659c5(u32[0x4a75f8])     # its WM_DESTROY (0x453b46) closes the movie and sets 0x4a75f8 back to -1 ; 0x4542bc-0x4542c2
    if u32[0x4dd8c4] != 0     # 0x4dd8c4 main window          ; 0x4542c7-0x4542ce
        InvalidateRect 0x465929(u32[0x4dd8c4], 0, 0)     # the whole client area, background not erased ; 0x4542d0-0x4542da
        UpdateWindow 0x465a13(u32[0x4dd8c4])                     ; 0x4542df-0x4542e5
    end
end
frame pop ebp; ret                                               ; 0x4542ea-0x4542eb
```
