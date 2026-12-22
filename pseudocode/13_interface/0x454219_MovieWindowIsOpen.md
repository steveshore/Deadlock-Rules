# 0x454219 MovieWindowIsOpen
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x454219 |
| Name | MovieWindowIsOpen |
| Range | 0x454219-0x454234 27 sha256:f5da22d70ce40ffb4b574c46a57ee746898d69a94556932879fa31de747e60cf |
| System | 13 |
| File | 13_interface/0x454219_MovieWindowIsOpen.md |
| Status | written |
| Build order | 0 |
| Tracker | 1862 |
| Rules | F37.12 |
| Arguments | cdecl, no arguments read |
| Returns | i32@eax 1 when a pop-up or dialog movie window is open, else 0 |
| Reads | 0x4a75fc:u32 pop-up or dialog movie window (0 or -1: none) |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x4257c9 MapAreaWindowTimerStep; 0x42b384 DiplomacyMessageQueueShowNext; 0x44d4c6 TutorialStepCheckAndAdvance; 0x44e60c SoundVoiceChatPushToTalkPoll; 0x44e7fa SoundTick; 0x4542ec AdvisorClipWindowOpenAndPlay; 0x454402 MoviePopUpClipPlayAndWait |
| Data | none |
| Tests |  |

## What it does

Tells whether a movie is showing: 1 when the pop-up or dialog movie window 0x4a75fc is neither 0 nor -1, else 0.

## Pseudocode

```
if u32[0x4a75fc] != 0 and u32[0x4a75fc] != -1     # pop-up or dialog movie window: 0 or -1 is none ; 0x454219-0x454229
    return 1                                                 ; 0x45422b
    frame ret                                                ; 0x454230
end
return 0                                                     ; 0x454231
frame ret                                                    ; 0x454233
```
