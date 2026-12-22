# 0x45417a MovieAndAdvisorClipWindowsClose
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45417a |
| Name | MovieAndAdvisorClipWindowsClose |
| Range | 0x45417a-0x4541c4 74 sha256:623780eff265718623ebfa42652c724055355d76e94084b5b768ced004d86ee6 |
| System | 15 |
| File | 15_sound_video/0x45417a_MovieAndAdvisorClipWindowsClose.md |
| Status | written |
| Build order | 1 |
| Tracker | 1860;207 |
| Rules | UI U11.4; F23.2 |
| Arguments | cdecl; none |
| Returns | none |
| Reads | 0x4a75fc:u32 pop-up or dialog movie window (0 or -1: none); 0x4dd8c4:u32 main window |
| Writes | none |
| Random | none |
| Calls | 0x4659c5; 0x465929; 0x465a13; 0x4542a7 AdvisorClipWindowClose |
| Called by | 0x427824 SkirineenTechnologyDialogCommand; 0x430a66 PointerPictureAttach; 0x43561d ResearchReportCommand; 0x4359ac SkirineenMarketOpenByPlayer; 0x435a8b HelpButtonCommand; 0x440fac GameCloseAndResourcesFree; 0x4411b8 WaitLoopMessagePump; 0x442dd1 MainRoutineAndTurnLoop; 0x4444d1 MouseModeCancelAndMoviesClose; 0x4539a6 VideoFrameStepAndMovieEnd; 0x45bb67 RaceDialogCommand; 0x45c808 LandingTimerTick; 0x45dec3 SkirineenMarketDialogInitialize |
| Data | audio_video.json#tables.video_cells |
| Tests |  |

## What it does

When the pop-up or dialog movie window 0x4a75fc exists (not 0 and not -1) it destroys it (its WM_DESTROY handler 0x453b46 closes the movie and sets 0x4a75fc back to -1) and, when the main window exists, invalidates and redraws the main window; then in every case it closes the advisor box window (0x4542a7).

## How it is used

Called at the last frame of a pop-up made with close 1 (0x4539a6), by a key press or left click while the pop-up wait flag 0x47fa8c is set (0x4411b8), as main-routine call 57 (0x442dd1, F23.2), and by the dialogs and commands in its Called by list before they open or close a screen.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x45417a-0x45417b
if u32[0x4a75fc] != 0 and u32[0x4a75fc] != -1     # 0x4a75fc pop-up or dialog movie window: 0 or -1 is none ; 0x45417d-0x45418d
    DestroyWindow 0x4659c5(u32[0x4a75fc])     # its WM_DESTROY (0x453b46) closes the movie and sets 0x4a75fc back to -1 ; 0x45418f-0x454195
    if u32[0x4dd8c4] != 0     # 0x4dd8c4 main window          ; 0x45419a-0x4541a1
        InvalidateRect 0x465929(u32[0x4dd8c4], 0, 0)     # the whole client area, background not erased ; 0x4541a3-0x4541ad
        UpdateWindow 0x465a13(u32[0x4dd8c4])                     ; 0x4541b2-0x4541b8
    end
end
AdvisorClipWindowClose 0x4542a7()     # then the advisor box, in every case ; 0x4541bd
frame pop ebp; ret                                               ; 0x4541c2-0x4541c3
```
