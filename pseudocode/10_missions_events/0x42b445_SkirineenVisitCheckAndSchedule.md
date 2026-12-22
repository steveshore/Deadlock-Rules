# 0x42b445 SkirineenVisitCheckAndSchedule
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42b445 |
| Name | SkirineenVisitCheckAndSchedule |
| Range | 0x42b445-0x42b526 225 sha256:9ab15b684ba3cd1c7fce779d37768bd0c1bb3378f9be2ef659318b954bcd5a87 |
| System | 10 |
| File | 10_missions_events/0x42b445_SkirineenVisitCheckAndSchedule.md |
| Status | written |
| Build order | 10 |
| Tracker | 960 |
| Rules | Black market + F37.1 |
| Arguments | stdcall ret 4; mode:i32@[ebp+8] (0 = check for a black market visit at the start of the local player's orders; any other value = only set the next-visit turn) |
| Returns | none (eax is left as the last step left it) |
| Reads | 0x4ed500:i32 turn number; 0x478eb4:i32 next-visit turn of the black market; 0x478538:u32 never written, always 0 (not 0 would stop the farewell clip); 0x4dd8bc:u32 program handle; 0x4dd8c4:u32 main window; clip + 2 (ptr clip file name), + 6 (i16 transcript string id) (clip table entry 0x4a7724 + 8 x clip, returned by 0x42a970) |
| Writes | 0x478eb4:i32 next-visit turn of the black market = turn number + the larger of 20 and (turn number - 2 + random 0 to 4) |
| Random | first generator x2 @0x42b490,0x42b4e0 |
| Calls | 0x465ab5; 0x440696 FirstGeneratorNext; 0x42a970 VideoClipPickBySpeakerAndSituation; 0x465917; 0x454402 MoviePopUpClipPlayAndWait |
| Called by | 0x42b526 SkirineenVisitScheduleForNewGame; 0x42b532 OrdersStartGreetingOrSkirineenVisit; 0x438579 SavedGameFileRead; 0x45dec3 SkirineenMarketDialogInitialize |
| Data | dialogs.json; audio_video.json#tables.clip_picks |
| Tests | T3-0x42b445-01 |

## What it does

With mode 0 and the turn number at or past the next-visit turn (signed), opens the black market dialog 13000 'Choose Your Poison' by itself (lParam 1), and after it closes plays the Skirineen farewell clip (situation 6) as a pop-up one time in 3; with mode 0 and the turn before the next visit it does nothing. Otherwise (after a visit, or with any other mode) it sets the next-visit turn to the turn number plus the larger of 20 and (turn number - 2 + a draw's remainder of 5), the comparison signed (spec .279251).

## How it is used

Mode 0 from the start of the local player's orders (0x42b532, not on turn 1); mode 1 from the new-game reset (0x42b526), the game load (0x4386fd) and the initialization of dialog 13000 itself (0x45df80). Draw order on a visit: first the draws made while dialog 13000 is open (its initialization runs 0x42b445(1), one draw at 0x42b4e0, and picks a clip with 0x42a970, one draw; the purchase dialogs inside it may draw more); then its own draw at 0x42b490 (remainder of 3); when that remainder is 0, one draw in the clip picker 0x42a970 (a random clip of the range); then its own draw at 0x42b4e0 (remainder of 5). With mode 1 only the draw at 0x42b4e0; with mode 0 and no visit due, none.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x108; push ebx     # 264 bytes of locals: two 32-bit numbers and a 256-byte text buffer ; 0x42b445-0x42b44e
if argument 1 == 0     # 0: a visit check at the start of the orders; 1: only set the next visit ; 0x42b44f-0x42b453
{
    if i32[0x4ed500] < i32[0x478eb4] (signed), return     # turn number below the next-visit turn: no visit, the next visit is kept (jumps to the frame exit) ; 0x42b459-0x42b464
    DialogBoxParamA 0x465ab5(u32[0x4dd8bc], 0x32c8, u32[0x4dd8c4], 0x45df90, 1)     # program handle; dialog 13000 'Choose Your Poison'; parent the main window; procedure 0x45df90; lParam 1 = opened by itself (its initialization 0x45dec3 plays Skirineen situation 3 and runs 0x42b445(1)); returns when it closes ; 0x42b46a-0x42b482
    if u32[0x478538] == 0     # never written, always 0 ; 0x42b487-0x42b48e
    {
        u32 draw = FirstGeneratorNext 0x440696()     # 0 to 32,767  ; 0x42b490
        if draw mod 3 == 0     # unsigned division by 3, the remainder kept: 1 time in 3 ; 0x42b495-0x42b4a0
        {
            ptr clip = VideoClipPickBySpeakerAndSituation 0x42a970(7, 6, -1)     # clip picker: speaker 7 Skirineen, situation 6 market chatter (leaving), a random clip of the range; 0 when there is none ; 0x42b4a2-0x42b4ad
            if clip != 0                                             ; 0x42b4af-0x42b4b1
            {
                LoadStringA 0x465917(u32[0x4dd8bc], sx16(i16[clip + 6]), address of text[0x100], 0x100)     # the clip's transcript (string id at + 6) into the local buffer ; 0x42b4b3-0x42b4ca
                MoviePopUpClipPlayAndWait 0x454402(u32[clip + 2], 1, address of text)     # play the clip as a pop-up (name pointer at + 2) with the transcript as caption ; 0x42b4cf-0x42b4db
            }
        }
    }
}
u32 draw5 = FirstGeneratorNext 0x440696()     # 0 to 32,767             ; 0x42b4e0
i32 gap = (draw5 mod 5) + (i32[0x4ed500] - 2)     # unsigned division by 5, the remainder 0 to 4 kept; plus the turn number less 2 ; 0x42b4e5-0x42b4f8
i32 least_gap = 20                                                    ; 0x42b4fb
if gap <= least_gap (signed), gap = least_gap     # the larger of the two, through a pointer to the chosen local ; 0x42b502-0x42b512
i32[0x478eb4] = gap + i32[0x4ed500]     # next-visit turn = turn number + the larger of 20 and (turn - 2 + random 0 to 4) ; 0x42b514-0x42b51a
frame pop ebx; mov esp, ebp; pop ebp; ret 4                     ; 0x42b51f-0x42b523
```
