# 0x452f5a BattleReplayEnd
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x452f5a |
| Name | BattleReplayEnd |
| Range | 0x452f5a-0x452f95 59 sha256:8301bbd8823086939c5a5ab23397ad925629f5ab1116f54626d68c27c26c1997 |
| System | 13 |
| File | 13_interface/0x452f5a_BattleReplayEnd.md |
| Status | written |
| Build order | 3 |
| Tracker | 1836 |
| Rules | F37.6; F37.1; UI U3.2 |
| Arguments | cdecl; none |
| Returns | none |
| Reads | 0x57e83c:u32 saved view; 0x57e840:u32 saved current territory number; 0x57e844:u32 saved View Stats Bar |
| Writes | 0x478f44:u32 watched battle replay flag = 0; 0x57e834:ptr replayed battle record = 0; 0x47fa9c:u32 view = the saved view; 0x478014:i32 current territory number = the saved one; 0x47faf0:u32 View Stats Bar = the saved setting |
| Random | none |
| Calls | 0x4529e9 SoundEffectJuggernautLoopStopAll; 0x44f52c MusicRaceModeStart |
| Called by | 0x452ff6 BattleReplayAgainButton; 0x453072 BattleReplayPreviousButton; 0x45309f BattleReplayNextButton; ptr@0x4816a0 |
| Data | none |
| Tests |  |

## What it does

Ends the replay of a Combat Report battle (Exit Battle Report, spec F37.6 .399531): stops both Juggernaut engine loops (0x4529e9), clears the watched battle replay flag and the replayed battle record, puts back the view, the current territory and the View Stats Bar setting saved by the replay start 0x452e86, and switches the music back to the race theme (0x44f52c). It redraws nothing itself.

## How it is used

The battle toolbar's Exit Battle Report button (pointer at 0x4816a0); Replay Battle 0x452ff6, Previous Battle 0x453072 and Next Battle 0x45309f call it first and then start the next replay (0x452e86), Previous and Next only when 0x452e42 or 0x452de5 finds a battle, so with none the replay simply ends. Once the view is no longer 2 the Combat Report's message-pump loop (0x4357dc) goes on.

## Pseudocode

```
frame push ebp; mov ebp, esp                                 ; 0x452f5a-0x452f5b
SoundEffectJuggernautLoopStopAll 0x4529e9()     # stops both Juggernaut engine loops ; 0x452f5d
u32[0x478f44] = 0     # watched battle replay flag: no battle is replayed ; 0x452f62-0x452f64
u32[0x57e834] = 0     # replayed battle record: none         ; 0x452f69-0x452f6b
u32[0x47fa9c] = u32[0x57e83c]     # view = the view saved by the replay start ; 0x452f70-0x452f75
u32[0x478014] = u32[0x57e840]     # current territory number = the one saved by the replay start ; 0x452f7a-0x452f7f
u32[0x47faf0] = u32[0x57e844]     # View Stats Bar = the setting saved by the replay start ; 0x452f84-0x452f89
MusicRaceModeStart 0x44f52c()     # back to the race music   ; 0x452f8e
frame pop ebp; ret                                           ; 0x452f93-0x452f94
```
