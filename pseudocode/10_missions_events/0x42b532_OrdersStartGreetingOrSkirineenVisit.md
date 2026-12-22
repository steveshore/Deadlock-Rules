# 0x42b532 OrdersStartGreetingOrSkirineenVisit
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42b532 |
| Name | OrdersStartGreetingOrSkirineenVisit |
| Range | 0x42b532-0x42b599 103 sha256:403f7916a69be66465b3a9224281d52361b81058d1e69d2f32802c127734a3af |
| System | 10 |
| File | 10_missions_events/0x42b532_OrdersStartGreetingOrSkirineenVisit.md |
| Status | written |
| Build order | 11 |
| Tracker | 962 |
| Rules | Black market; Assets: Videos + F37.1 |
| Arguments | cdecl, no arguments |
| Returns | none (eax is left as the last step left it) |
| Reads | 0x4ed500:u32 turn number; 0x47fa78:ptr local player record (+ 2 i8 race); 0x4dd8bc:u32 program handle; clip + 2 (ptr clip file name), + 6 (i16 transcript string id) (clip table entry 0x4a7724 + 8 x clip, returned by 0x42a970) |
| Writes | none (0x42b445 writes the next-visit turn 0x478eb4) |
| Random | none |
| Calls | 0x42a970 VideoClipPickBySpeakerAndSituation; 0x465917; 0x454402 MoviePopUpClipPlayAndWait; 0x42b445 SkirineenVisitCheckAndSchedule |
| Called by | 0x4362ca AllPlayersOrdersGive |
| Data | audio_video.json#tables.clip_picks |
| Tests |  |

## What it does

At the start of the local player's orders: on turn 1 plays a game start greeting clip of the local player's race (situation 3) as a pop-up with its transcript; on every other turn runs the black market visit check 0x42b445(0).

## How it is used

Called by AllPlayersOrdersGive 0x4362ca (at 0x43632b). Draw order: it draws nothing itself; on turn 1 the clip picker 0x42a970 draws once (a random clip of the range); on other turns the draws are those of 0x42b445(0).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x100; push ebx     # 256-byte local text buffer ; 0x42b532-0x42b53b
if u32[0x4ed500] == 1     # turn number 1: the game start greeting instead of the black market check ; 0x42b53c-0x42b543
{
    ptr clip = VideoClipPickBySpeakerAndSituation 0x42a970(sx8(i8[u32[0x47fa78] + 2]), 3, -1)     # clip picker: speaker = the local player's race (record + 2), situation 3 game start greeting, a random clip; 0 when there is none ; 0x42b545-0x42b558
    if clip != 0                                                     ; 0x42b55a-0x42b55c
    {
        LoadStringA 0x465917(u32[0x4dd8bc], sx16(i16[clip + 6]), address of text[0x100], 0x100)     # the clip's transcript (string id at + 6) ; 0x42b55e-0x42b575
        MoviePopUpClipPlayAndWait 0x454402(u32[clip + 2], 1, address of text)     # play the clip as a pop-up (name pointer at + 2) with the transcript as caption; then to the exit ; 0x42b57a-0x42b58b
    }
}
else
{
    SkirineenVisitCheckAndSchedule 0x42b445(0)     # open the black market when its next-visit turn has come, and set the next visit ; 0x42b58d-0x42b58f
}
frame pop ebx; mov esp, ebp; pop ebp; ret                             ; 0x42b594-0x42b598
```
