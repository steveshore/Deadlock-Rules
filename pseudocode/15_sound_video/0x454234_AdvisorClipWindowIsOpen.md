# 0x454234 AdvisorClipWindowIsOpen
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x454234 |
| Name | AdvisorClipWindowIsOpen |
| Range | 0x454234-0x45424f 27 sha256:0ea1b6bf003ca2a3b6e0c08d5801a07df6b76c447ed54098a743d2b453576423 |
| System | 15 |
| File | 15_sound_video/0x454234_AdvisorClipWindowIsOpen.md |
| Status | written |
| Build order | 0 |
| Tracker | 1863 |
| Rules | UI U11.1 |
| Arguments | cdecl; none |
| Returns | u32@eax 1 when the advisor box window exists (0x4a75f8 not 0 and not -1), else 0 |
| Reads | 0x4a75f8:u32 advisor box window (0 or -1: none) |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x44e60c SoundVoiceChatPushToTalkPoll; 0x44e7fa SoundTick; 0x454013 MoviePopUpWindowOpenAndPlay |
| Data | audio_video.json#tables.video_cells |
| Tests |  |

## What it does

Returns 1 when the advisor box window 0x4a75f8 exists (neither 0 nor -1), else 0.

## How it is used

Read by the sound code (0x44e60c, 0x44e7fa) to tell whether an advisor box movie is playing, and by the pop-up movie 0x454013, which opens no pop-up while it is 1.

## Pseudocode

```
if u32[0x4a75f8] == 0 or u32[0x4a75f8] == -1     # 0x4a75f8 advisor box window: none ; 0x454234-0x454244
    return 0                                                     ; 0x45424c
    frame ret                                                    ; 0x45424e
end
return 1                                                         ; 0x454246
frame ret                                                        ; 0x45424b
```
