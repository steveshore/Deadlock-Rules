# 0x45b95f RaceDialogSelectedRaceShow
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45b95f |
| Name | RaceDialogSelectedRaceShow |
| Range | 0x45b95f-0x45b9d9 122 sha256:72eac2eabc828ac275097822bf94696f2eb465c3a841fc07034cd21907ae3d62 |
| System | 13 |
| File | 13_interface/0x45b95f_RaceDialogSelectedRaceShow.md |
| Status | written |
| Build order | 7 |
| Tracker | 1987 |
| Rules | T4 |
| Arguments | stdcall ret 8; dialog:u32@[ebp+8] (the Select Your Race dialog, 9800); race:u32@[ebp+0xc] (the selected race 0x4af1b0, pushed by every caller; not read) |
| Returns | none (eax is left as 0x4540fe or 0x4546ad left it) |
| Reads | 0x4af1b0:u32 selected race (0 to 6); 0x4a1394:ptr race description texts, 7 pointers by race (0x4a1394 + 4 x race); 0x499c20:u32 tutorial runs; 0x4af1b4:ptr race movie file names, 7 pointers by race (0x4af1b4 + 4 x race; MISC\RACE_CH.SMK to MISC\RACE_UV.SMK) |
| Writes | 0x4a75cc:i32 movie repeat count (-1 once the race movie has opened: it repeats without end) |
| Random | none |
| Calls | 0x465a55; 0x465a61; 0x4540fe MovieInDialogControlPlay; 0x4659c5; 0x4546ad AdvisorClipStillPictureShow |
| Called by | 0x45b8cb RaceDialogPickerAdvance; 0x45ba81 RaceDialogInitialize; 0x45bb67 RaceDialogCommand |
| Data | strings.json#tables.string_pointers; audio_video.json#tables.race_movies; dialogs.json#dialogs.9800 |
| Tests |  |

## What it does

Shows the selected race (0x4af1b0) in Select Your Race (9800, T4): its description in text 46, then, when control 17 still exists and the tutorial is not running, its movie in control 17 (0x4540fe), set to repeat without end. Otherwise, or when the movie does not open, it destroys control 17 (when there is one) and shows the race's still at 10, 10 (0x4546ad, mode 1).

## How it is used

Called by the initialization 0x45ba81 after the first race is drawn (0x45bb44), by the timer's picker change 0x45b8cb for each new pick (0x45b94f), and by the commands 0x45bb67 when a race button (10 to 16) picks a race other than the selected one (0x45bb9f) and after the Advice help closes (0x45bbc0).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi             ; 0x45b95f-0x45b963
u32 dialog = argument 1     # the Select Your Race dialog (9800); argument 2 (the race every caller pushes) is not read ; 0x45b964
u32 race = u32[0x4af1b0]     # 0x4af1b0 selected race, 0 to 6 ; 0x45b967
SetDlgItemTextA 0x465a55(dialog, 0x2e, u32[0x4a1394 + race * 4])     # 0x4a1394 race description texts: text 46, the race's ability panel ; 0x45b96c-0x45b976
u32 video_control = GetDlgItem 0x465a61(dialog, 0x11)     # control 17, the XenoVideo control; 0 once it has been destroyed ; 0x45b97b-0x45b97e, 0x45b983
if video_control != 0 and u32[0x499c20] == 0     # 0x499c20 tutorial runs ; 0x45b985-0x45b990
    race = u32[0x4af1b0]                                     ; 0x45b996
    if MovieInDialogControlPlay 0x4540fe(u32[0x4af1b4 + race * 4], video_control, dialog, 0) != 0     # 0x4af1b4 race movie names (MISC\RACE_CH.SMK ...) ; 0x45b992-0x45b995, 0x45b99b-0x45b9a2, 0x45b9a7-0x45b9a9
        u32[0x4a75cc] = 0xffffffff     # 0x4a75cc movie repeat count: -1 repeats the movie without end ; 0x45b9ab
        return     # jumps to the frame exit                 ; 0x45b9b5
    end
end
if video_control != 0                                        ; 0x45b9b7-0x45b9b9
    DestroyWindow 0x4659c5(video_control)                    ; 0x45b9bb-0x45b9bc
end
AdvisorClipStillPictureShow 0x4546ad(dialog, 10, 10, u32[0x4af1b0], 1)     # the race's still at 10, 10 (mode 1: race still) ; 0x45b9c1-0x45b9ce
frame pop esi; pop ebx; pop ebp; ret 8                       ; 0x45b9d3-0x45b9d6
```
