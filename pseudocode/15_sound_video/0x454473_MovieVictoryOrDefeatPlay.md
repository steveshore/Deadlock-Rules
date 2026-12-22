# 0x454473 MovieVictoryOrDefeatPlay
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x454473 |
| Name | MovieVictoryOrDefeatPlay |
| Range | 0x454473-0x45458f 284 sha256:5984a617813e16d23fb19cad3a8b3839d77300384c2424f27eadaf15701f29c3 |
| System | 15 |
| File | 15_sound_video/0x454473_MovieVictoryOrDefeatPlay.md |
| Status | written |
| Build order | 10 |
| Tracker | 1870 |
| Rules | Assets: Videos |
| Arguments | stdcall ret 4; message:i32@[ebp+8] (end message: 92 or 93 defeat, 94 victory; any other value leaves the clip record as the caller's ebx) |
| Returns | u32@eax 1 when the movie opened (0x454402); 0 when there is no clip or it did not open |
| Reads | 0x47fa78:ptr local player record (+ 2 i8 race); 0x47fae0:u32 Use Large Cinematics; 0x4dd8bc:u32 program handle; 0x4a7688 text 'H'; 0x4a768a text 'L'; the clip record returned by 0x42a970 (video clip table 0x4a7724): + 2 file name, + 6 i16 transcript string id |
| Writes | 0x4a7614:u32 end movie playing flag (1 during the routine, 0 at its end; never read) |
| Random | none |
| Calls | 0x4542a7 AdvisorClipWindowClose; 0x42a970 VideoClipPickBySpeakerAndSituation; 0x442622 MainWindowChildWindowsDestroy; 0x4371aa MessageLogClear; 0x45f37c; 0x465917; 0x45424f VideoPaletteRangeSet; 0x454402 MoviePopUpClipPlayAndWait |
| Called by | 0x436d06 GameEndMessageHandler; 0x442929 HomeTerritoryLostSurrenderPrompt |
| Data | audio_video.json#tables.video_clips; audio_video.json#tables.clip_picks |
| Tests |  |

## What it does

Closes the advisor box, picks the local player's race clip of situation 34 (defeat movie, messages 92 and 93) or 33 (victory movie, message 94), destroys the speed bar and background windows (0x442622) and clears the message log (0x4371aa); then, when there is a clip, plays its file name with 'H' (Use Large Cinematics on) or 'L' added as a modal pop-up with its transcript as caption (0x454402), with the movie palette range set to entries 10 to 245 during the play and back to 80 to 143 after.

## How it is used

Called by the game end handler 0x436d06 (messages 92 to 94; it shows a still screen when this returns 0) and after an accepted surrender by 0x442929 (message 92, no still). Draw order: one first-generator draw, inside 0x42a970 (variant -1), after the advisor box closes and before the windows are destroyed; then the pop-up's message loop in 0x454402 lets the 66-millisecond timer run.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, 0xfffffec0 (0x140 bytes of locals); push ebx; push esi; push edi ; 0x454473-0x45447e
# locals: movie_name 64 bytes at [ebp-0x40]; transcript 256 bytes at [ebp-0x140]
u32[0x4a7614] = 1     # 0x4a7614 end movie playing flag, never read ; 0x45447f
AdvisorClipWindowClose 0x4542a7() ; 0x454489
# clip_record (ebx) is set only for messages 92 to 94
if argument 1 - 92 < 2 (unsigned)     # messages 92 and 93: defeat ; 0x45448e-0x454497
{
    # speaker: the local player's race (0x47fa78 local player record + 2); situation 34 defeat movie; variant -1 random
    ptr clip_record = VideoClipPickBySpeakerAndSituation 0x42a970(sx8(i8[u32[0x47fa78] + 0x2]), 0x22, -1)     # 0x47fa78 local player record ; 0x45449d-0x4544b2
}
else if argument 1 == 94     # victory ; 0x454499
{
    # situation 33 victory movie
    clip_record = VideoClipPickBySpeakerAndSituation 0x42a970(sx8(i8[u32[0x47fa78] + 0x2]), 0x21, -1) ; 0x4544b4-0x4544c7
}
else
{
    skip the pick     # any other message: clip_record keeps the caller's ebx; only the 90 and 91 call 0x436d55 would pass one, and it is never reached ; 0x45449b
}
MainWindowChildWindowsDestroy 0x442622()     # destroys the speed bar and background windows ; 0x4544c9
MessageLogClear 0x4371aa()     # clears the message log ; 0x4544ce
if clip_record == 0     # the range holds no clip ; 0x4544d3-0x4544d5
{
    u32[0x4a7614] = 0 ; 0x45457d-0x45457f
    return 0 ; 0x454584
}
strcpy(movie_name, u32[clip_record + 0x2])     # inline string copy of the clip's file name (video clip table + 2), no length limit: repne scasb for the length, then rep movsd and rep movsb ; 0x4544db-0x4544fe
if u32[0x47fae0] != 0     # 0x47fae0 Use Large Cinematics ; 0x454500-0x454507
{
    call 0x45f37c(movie_name, 0x4a7688)     # C runtime strcat (cdecl) of 'H' ; 0x454509-0x45451a
}
else
{
    call 0x45f37c(movie_name, 0x4a768a)     # C runtime strcat (cdecl) of 'L' ; 0x45451c-0x45452a
}
LoadStringA 0x465917(u32[0x4dd8bc], sx16(i16[clip_record + 0x6]), transcript, 0x100)     # 0x4dd8bc program handle; the clip's transcript string id (video clip table + 6) ; 0x45452d-0x454544
VideoPaletteRangeSet 0x45424f(10, 0xec)     # a frame may change palette entries 10 to 245 ; 0x454549-0x454550
u32 played = MoviePopUpClipPlayAndWait 0x454402(movie_name, 0, transcript)     # popup 0, caption the transcript; 1 when the movie opened ; 0x454555-0x454567
VideoPaletteRangeSet 0x45424f(0x50, 0x40)     # back to entries 80 to 143 ; 0x454569-0x45456d
u32[0x4a7614] = 0 ; 0x454572-0x454574
return played ; 0x454579-0x45457b
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4 ; 0x454586-0x45458c
```
