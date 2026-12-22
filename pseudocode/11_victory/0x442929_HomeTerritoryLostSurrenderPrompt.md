# 0x442929 HomeTerritoryLostSurrenderPrompt
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x442929 |
| Name | HomeTerritoryLostSurrenderPrompt |
| Range | 0x442929-0x442b34 523 sha256:2a900711fb60aabee105f0b07beb5e04cae7b738675008a2845ad372694c0d96 |
| System | 11 |
| File | 11_victory/0x442929_HomeTerritoryLostSurrenderPrompt.md |
| Status | written |
| Build order | 23 |
| Tracker | 1421;196 |
| Rules | F25.1 |
| Arguments | cdecl; none |
| Returns | none |
| Reads | 0x47fa78:u32 local player record (player +0x1 i8 player type, 0 = not in the game; +0x2 i8 race; +0x6 i16 home territory, -1 = none); 0x4dd920:u32 local player; 0x4ed50c+0x1:i8 player type, 0x4ed50c+0x2:i8 race, player records of 0x25e bytes, slots 0 to 6; 0x4f241e+0x20:i8 territory owner, territory records of 0x6ce bytes (also read as 0x4f243e); 0x47fcda-0x47fcf4:26-byte defaults of the surrender dialog record (situation 22, picture 1, all else 0); 0x4a16d0-0x4a16f0:u32 text pointers "Surrender", "Are you quite sure you wish to surrender?", "Accepting Surrender" and its text, "We have lost the planet!" and its text, "Refusing Surrender" and its text; 0x4a1058:u32 pointer to "OK"; 0x4a105c:u32 pointer to "Cancel"; 0x4a1060:u32 pointer to "Yes"; 0x4a1064:u32 pointer to "No"; 0x4dd8bc:u32 program handle; 0x4dd8c4:u32 main window |
| Writes | local player record +0x6:i16 home territory, set to -1 before the question; 0x4dd918:u32 quit flag, set to 1 after a surrender |
| Random | none |
| Calls | 0x465ab5; 0x44552e SendColonyLeavesGame; 0x454473 MovieVictoryOrDefeatPlay |
| Called by | 0x442dd1 MainRoutineAndTurnLoop |
| Data | none |
| Tests |  |

## What it does

When the local player is still in the game and their home territory (player +0x6) is set and owned by anyone else (or neutral), it forgets the home territory and asks the Surrender question in dialog 10200, spoken by the owner's race, or for a neutral home by the race of the first other colony still in the game (no prompt when there is none). Yes shows Accepting Surrender (situation 23) and We have lost the planet! (situation 30, the player's own race), then the local player leaves the game (0x44552e, command 13), the defeat movie of message 92 plays (0x454473) and the quit flag 0x4dd918 is set; No or Escape shows Refusing Surrender (situation 24).

## How it is used

Start-of-turn step 0.7 of the turn loop, called at 0x44323a just before 0.8 HomeTerritoryForgetWhenOwnedByOthers 0x4428d6. Draw order: the routine draws nothing itself; each dialog it opens picks its advisor clip in the dialog procedure 0x43694d through 0x42a970 (a first generator draw), so the draws come question first, then on Yes the Accepting and Lost dialogs, then the defeat movie's clip pick in 0x454473; on No the Refusing dialog only. The colony removal SendColonyLeavesGame 0x44552e (0x442adc, for the local player) comes between the Lost dialog and the movie; its only draws are those of the map relayout 0x4253ce (0x441f80), as that routine's file gives them by view: ColonyLeavesGameApply 0x441d98 opens no dialog and drops no network player for the local colony (0x441e8f, 0x441eba), and the send 0x446945 waits only for a computer player (0x446989).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x1c; push ebx; push esi; push edi ; 0x442929-0x442931
ptr record = address of local_0x1c     # 26-byte record of dialog 10200: +0 speaker race, +4 situation, +8 title, +0xc text, +0x10 picture, +0x12 button 10 text, +0x16 button 2 text ; 0x442932
ptr player_records = 0x4ed50c     # player records of 0x25e bytes      ; 0x442935
if u8[u32[0x47fa78] local_player_record + 0x1] == 0, return     # player type 0: the local player is no longer in the game ; 0x44293a-0x442943
if u16[u32[0x47fa78] + 0x6] == 0xffff, return     # home territory already forgotten (-1) ; 0x442949-0x442953
i32 home = sx16(i16[u32[0x47fa78] + 0x6])     # home territory number   ; 0x442959-0x44295e
if sx8(i8[home * 0x6ce + 0x4f243e]) == u32[0x4dd920] local_player, return     # territory owner (+0x20) is the local player; the product is written 0x367 x 2, signed, low 32 bits ; 0x442962-0x442976
i32 speaker = -1                                                ; 0x44297c
ptr home_territory = sx16(i16[u32[0x47fa78] + 0x6]) * 0x6ce + 0x4f241e     # territory records of 0x6ce bytes; signed, low 32 bits ; 0x44297f-0x44298e
if sx8(i8[home_territory + 0x20]) == -1     # neutral home: the speaker is the race of the first other colony still in the game ; 0x442994-0x442999
{
    i32 slot = 0                                                ; 0x44299b
    while slot < 7 (signed)     # tested at the end of each pass; the first pass always runs; when no colony is found, speaker stays -1 ; 0x4429c0-0x4429c5
    {
        if slot != u32[0x4dd920] and u8[player_records + slot * 0x25e + 0x1] != 0     # another slot whose player type is not 0 ; 0x44299d-0x4429b0
        {
            speaker = sx8(i8[player_records + slot * 0x25e + 0x2])     # its race; the product is written 0x12f x 2 ; 0x4429b2-0x4429b8
            break                                               ; 0x4429bd
        }
        slot = slot + 1                                         ; 0x4429bf
    }
}
else
{
    speaker = sx8(i8[player_records + sx8(i8[home_territory + 0x20]) * 0x25e + 0x2])     # race of the owner; signed, low 32 bits ; 0x4429c7-0x4429d1
}
if speaker == -1, return     # no speaker: no prompt              ; 0x4429d6-0x4429d9
copy 26 bytes from 0x47fcda surrender_record_defaults to record     # 6 32-bit numbers then one 16-bit number: situation 22, picture 1, everything else 0 ; 0x4429df-0x4429ed
u32[record + 0x0] = speaker                                     ; 0x4429ef
u32[record + 0x8] = u32[0x4a16d0]     # title "Surrender"        ; 0x4429f1-0x4429f6
u32[record + 0xc] = u32[0x4a16d4]     # text "Are you quite sure you wish to surrender?" ; 0x4429f9-0x4429fe
u32[record + 0x12] = u32[0x4a1060]     # button 10 "Yes"         ; 0x442a01-0x442a06
u32[record + 0x16] = u32[0x4a1064]     # button 2 "No"           ; 0x442a09-0x442a0e
u16[u32[0x47fa78] + 0x6] = 0xffff     # forget the home territory: the question is asked once ; 0x442a11-0x442a16
i32 answer = DialogBoxParamA 0x465ab5(u32[0x4dd8bc] program_handle, 10200, u32[0x4dd8c4] main_window, procedure 0x43694d, record)     # 1 = Yes (button 10), 2 = No or Escape (button 2) ; 0x442a1c-0x442a33
u32[record + 0x12] = u32[0x4a1058]     # button 10 "OK" for the dialogs that follow ; 0x442a38-0x442a3e
u32[record + 0x16] = u32[0x4a105c]     # button 2 "Cancel"       ; 0x442a41-0x442a47
if answer == 1                                                  ; 0x442a4a-0x442a4b
{
    u32[record + 0x4] = 23     # situation 23                     ; 0x442a59
    u32[record + 0x8] = u32[0x4a16d8]     # title "Accepting Surrender" ; 0x442a60-0x442a65
    u32[record + 0xc] = u32[0x4a16dc]     # text "All colonists are evacuating to our colony ship. ..." ; 0x442a68-0x442a6d
    u16[record + 0x10] = 18     # picture 18                      ; 0x442a70
    DialogBoxParamA 0x465ab5(u32[0x4dd8bc], 10200, u32[0x4dd8c4], procedure 0x43694d, record)     # result not used ; 0x442a76-0x442a8d
    u32[record + 0x0] = sx8(i8[u32[0x47fa78] + 0x2])     # speaker: the local player's own race ; 0x442a92-0x442a9b
    u32[record + 0x4] = 30     # situation 30                     ; 0x442a9d
    u32[record + 0x8] = u32[0x4a16e0]     # title "We have lost the planet!" ; 0x442aa4-0x442aa9
    u32[record + 0xc] = u32[0x4a16e4]     # text "Fill your thoughts with vengeance, colony leader. ..." ; 0x442aac-0x442ab1
    u16[record + 0x10] = 18     # picture 18                      ; 0x442ab4
    DialogBoxParamA 0x465ab5(u32[0x4dd8bc], 10200, u32[0x4dd8c4], procedure 0x43694d, record)     # result not used ; 0x442aba-0x442ad1
    call 0x44552e(u32[0x4dd920])     # the local player leaves the game: command 13, then the colony is removed (0x441d98) ; 0x442ad6-0x442adc
    MovieVictoryOrDefeatPlay 0x454473(92)     # defeat movie of message 92 ; 0x442ae1-0x442ae3
    u32[0x4dd918] quit_flag = 1     # ends the turn loop             ; 0x442ae8
    return                                                      ; 0x442af2
}
if answer == 2     # any other answer (-1: the dialog could not open) does nothing more ; 0x442a4d-0x442a54
{
    u32[record + 0x4] = 24     # situation 24                     ; 0x442af4
    u32[record + 0x8] = u32[0x4a16e8]     # title "Refusing Surrender" ; 0x442afb-0x442b00
    u32[record + 0xc] = u32[0x4a16ec]     # text "So you are going to fight on. ..." ; 0x442b03-0x442b08
    u16[record + 0x10] = 1     # picture 1                        ; 0x442b0b
    DialogBoxParamA 0x465ab5(u32[0x4dd8bc], 10200, u32[0x4dd8c4], procedure 0x43694d, record)     # result not used ; 0x442b11-0x442b28
}
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret     ; 0x442b2d-0x442b33
```
