# 0x441680 NewGamePlayersAndWorldSetup
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x441680 |
| Name | NewGamePlayersAndWorldSetup |
| Range | 0x441680-0x44195c 732 sha256:2fa87d090d0d95caea6cf019bb4889e2fbb7465ad4cbf689ea444e8f8219f864 |
| System | 1 |
| File | 01_setup_world/0x441680_NewGamePlayersAndWorldSetup.md |
| Status | written |
| Build order | 25 |
| Tracker | 1395;173 |
| Rules | Formulas 29; F18.2; F23.2; F33.16 + F29.2 |
| Arguments | cdecl; none |
| Returns | i32@eax always 0 (the caller 0x4430e2 does not read it) |
| Reads | 0x4dd920:i32 local player; 0x499c20:u32 tutorial runs; 0x4ed504:u32 game seed; 0x47fb58:i32 computer skill level (0 to 4 presets, 5 Custom); 0x4af074-0x4af088:u32 computer flags of each preset skill (5 entries, indexed by the skill); 0x47fb48:i32 player count; 0x4ed50c:player records of 0x25e bytes (the address is used as a number): record + 1 (u8 player type), + 6 (i16 home territory number); 0x47fa78:ptr local player record (read back for its home territory); 0x4dd918:u32 quit flag; 0x4ed4f8:u32 computer team roll (read back); 0x4994ac-0x499634:u8 computer type table (by computer count 0 to 6, 56 bytes each: 8 rows by team roll, 7 bytes each: the type of the 1st to 7th computer placed); 0x4f241e:territory records of 0x6ce bytes (the address is used as a number): territory + 0x664 (i16 route cost of player 1); 0x4ed500:u32 turn number (passed to 0x4424e5); 0x478014:i32 current territory number (read back); 0x4f243a:u32 territory records + 0x1c flags (territory n at 0x4f241e + 0x6ce x n + 0x1c); 0x47fb50:u32 Random Events option |
| Writes | 0x4ed500:u32 turn number (0); 0x47fa78:ptr local player record (0x4ed50c + 0x25e x local player); 0x47fb5c:u32 computer flags (the preset's flags, only when the skill is below 5); 0x47fb60:u32 world seed 1 and 0x47fb64:u32 world seed 2 (outside the tutorial only); 0x4ed50c player records, for each slot below the player count: record + 0 (u8 player number), + 1 (u8 player type: 1 for the local slot, 0x7f for a slot of type 0, then the computer type from the table), + 2 (u8 race, 0xff = none yet), + 0xb (u8 tax level 2), + 0xc (i32 credits 500), + 0x38 (u8 Send Message recipients 0x7f), + 0x3a (u8 current research 0); 0x499c34:u32 current tutorial step (5, 6, then 7); 0x4ed4f8:u32 computer team roll (0 to 7); 0x478014:i32 current territory number (the local player's home); 0x4f243a:u32 territory records + 0x1c flags (bit 0x1 set on the local player's home) |
| Random | second generator x3 @0x4416ed,0x4416f7,0x4417ea |
| Calls | 0x4636cc SecondGeneratorSetSeed; 0x4636e0 SecondGeneratorNextShort; 0x44f592 MusicModeSetStopped; 0x45bcef RaceDialogRun; 0x439737 WorldBuild; 0x45cd1c LandingStageRun; 0x440678 RandomBelowLimit; 0x422f48 ReachableTerritoriesSearch; 0x4120a4 ComputerPlayerPersonalitySetup; 0x430287 DebugLogMessageWrite; 0x4424e5 NetworkSynchronizationWait; 0x4414c8 HomeSettlementSetup; 0x42306f TerritoryShrineAndArtifactCheck; 0x43c420 ArtifactsAndNativeShrinesPlacement |
| Called by | 0x442dd1 MainRoutineAndTurnLoop |
| Data | setup.json#tables.skill_flags |
| Tests | T3-0x441680-01 |

## What it does

Sets up a new game (spec Formulas 29, F18.2, F23.2, F33.16): turn number 0, the second generator reseeded with the game seed (0 in the tutorial), the preset skill's computer flags, world seeds 1 and 2 drawn (not in the tutorial), the local slot made human and every slot given its number, 500 credits, tax level 2, no race and no research; then it runs the race screen 0x45bcef, the world build 0x439737 and the landing stage 0x45cd1c. Unless the player quit, it gives each computer slot (type 0) a personality type from table 0x4994ac (row by the computer count and a 1-in-8 team roll, column by nearness of the slot's home to the local player's home by air, nearest first) with its personality setup 0x4120a4, waits for the network, sets up every home settlement (0x4414c8, 0x42306f), makes the local home the current territory and, with Random Events on, places the artifacts and Native Shrines (0x43c420).

## How it is used

Called once per new game by the main routine at 0x4430e2 (skipped for a game loaded at setup). Generators: every draw comes from the second generator (lower 32 bits of its seed at 0x4b3e44), but for the draws of the personality setups in step 6, which come from the first; the second is seeded at 0x4416b6 with 0 (tutorial) or at 0x4416c4 with the game seed 0x4ed504. Draw order: (1) outside the tutorial, world seed 1 then world seed 2 (SecondGeneratorNextShort 0x4416ed, 0x4416f7); MusicModeSetStopped 0x44f592 (0x4417a5) draws nothing. (2) RaceDialogRun 0x45bcef (0x4417aa): first NetworkSynchronizationSingleWait 0x44252a (0x45bcf3), which draws only in a network game: one RandomShort 0x44066c on the host (0x44243a in 0x4423ce) and the matching one on each other machine (0x4466a6, when the host's command 50 is applied); then, as the dialog opens, RaceDialogInitialize 0x45ba81: the same synchronization again (0x45ba95) and, unless the quit flag is set, in a network game RandomBelowLimit(player count) for the first picker (0x45bb12) and always RandomBelowLimit(7) for the race shown first (0x45bb33); then, pick by pick, a computer colony's pick draws its race (FreeRaceRandomPick 0x45b76c called at 0x45ba29, RandomBelowLimit(7) at 0x45b783), a human's pick draws nothing for itself, and after either kind, unless the round is over, RaceDialogPickerAdvance 0x45b8cb draws the next picker's preselected race the same way (0x45b91e); last, only when the dialog returned 0, one 0x45b76c draw for each slot below the player count in slot order (0x45bd1d). (3) WorldBuild 0x439737 (0x4417b9): a fresh world seed 1 (0x439769, replacing the one of step 1), with which the generator is seeded (0x439772); then the territory rectangles 0x438ca2, the growth 0x438ed2, the terrain and oceans 0x439469 and the territory names 0x43c170 > 0x44e07e (0x44e0a5); when 0x43c170 returns 0 all this starts again from a new world seed 1; then the generator is seeded with world seed 2 (0x4398b5) and the world picture 0x43f115 draws, then the square kinds and bonuses of 0x43c64d (0x43c5ed and 0x43c61a in 0x43c563), each in the order its own file gives; so the later steps continue from the stream of world seed 2, not from the game seed. (4) unless the quit flag is set, LandingStageRun 0x45cd1c (0x4417d1): NetworkSynchronizationWait 0x4424e5 (0x45cd22), in a network game two synchronizations (0x4424ed, 0x44251c) with one draw each as in step 2; then LandingDialogInitialize 0x45c91e draws RandomBelowLimit(player count) for the first picker in a single-player game only (0x45c9c7); the picks themselves draw nothing, neither the computer colonies' (0x45c808, LandingBestScoringTerritory 0x45cb34) nor the humans' (0x45ccc4), nor the picks made when the dialog could not run (0x45cd64, 0x45cd73). (5) unless the quit flag is set, which ends the routine (0x4417d6), the team roll RandomBelowLimit(8) at 0x4417ea; ReachableTerritoriesSearch 0x422f48 draws nothing. (6) for each computer placed, ComputerPlayerPersonalitySetup 0x4120a4 (0x4418b2) calls the setup routine of the type (indirect call at 0x412146 through the personality table, pointer at 0x470b14 + 0x18 x (type - 3)), which draws from the first generator (0x440696): SenatorBobSetup 0x4115ba (type 3) once (0x4115f8) and, when bit 0 of that number is 0, once more in ComputerPlayerRaceOpeningScriptChoose 0x417774 (0x4177a9); TechademusSetup 0x411ea8 (type 6) once (0x411eba) and then once in 0x417774; WilliamTheCoolSetup 0x4117b0 (type 4), PsychoPsusieSetup 0x411c9d (type 5) and SpyderTheSpoilerSetup 0x411ce8 (type 7) once, in 0x417774 (the race screen has given every slot a race 0 to 6 by then, so 0x417774 always draws); DebugLogMessageWrite 0x430287, run when no slot is found, draws nothing. (7) NetworkSynchronizationWait 0x4424e5 (0x4418d3): again two synchronization draws in a network game, none outside one. (8) unless the quit flag is set, the home settlements: HomeSettlementSetup 0x4414c8 draws nothing, and TerritoryShrineAndArtifactCheck 0x42306f draws nothing here, because the ancient-artifact flag (territory + 0x1c bit 0x10) that its draw in ArtifactFind 0x441aea needs is set only in step 9 (0x43c469) and is cleared with the whole record by the world build (0x43c1ff). (9) with Random Events on, ArtifactsAndNativeShrinesPlacement 0x43c420 (0x44194e): for each territory record 0 to the territory count RandomBelowLimit(8) at 0x43c43e, then RandomBelowLimit(10) at 0x43c47c only for a new artifact territory while the shrine count is not 0. While a dialog, a wait or the world build passes window messages on, the main window's timer step GameTimerStep 0x444445 can run between these draws: its movie and music ticks draw from the first generator, and the received commands it applies are where command 50 and, for another machine's race pick, command 47 make the draws named in step 2; the copy check 0x42fe65 does not draw, as the turn number is 0 (0x42fe68).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8; push ebx; push esi; push edi ; 0x441680-0x441688
ptr records = 0x4ed50c     # player records, 0x25e bytes each (slot n at 0x4ed50c + 0x25e x n) ; 0x441689
i32 computer_count = 0     # slots other than the local one whose type is 0 ; 0x44168e-0x441690
u32[0x4ed500] turn_number = 0     # the main routine sets 1 before the turn loop (0x4430f8) ; 0x441693-0x441695
ptr[0x47fa78] local_player_record = records + i32[0x4dd920] local_player * 0x25e     # signed multiply, lower 32 bits kept ; 0x44169a-0x4416a6
if u32[0x499c20] tutorial_runs != 0                              ; 0x4416ab-0x4416b2
    SecondGeneratorSetSeed 0x4636cc(0)     # pop ecx removes the argument ; 0x4416b4-0x4416bc
else
    SecondGeneratorSetSeed 0x4636cc(u32[0x4ed504] game_seed)     # pop ecx removes the argument ; 0x4416be-0x4416c9
end
if i32[0x47fb58] computer_skill_level < 5 (signed)     # a preset skill, not 5 Custom ; 0x4416ca-0x4416d1
    u32[0x47fb5c] computer_flags = u32[0x4af074 + 4 x computer_skill_level]     # flags of the preset ; 0x4416d3-0x4416df
end
if tutorial_runs == 0                                            ; 0x4416e4-0x4416eb
    u32[0x47fb60] world_seed_1 = SecondGeneratorNextShort 0x4636e0()     # 0 to 32,767 ; 0x4416ed-0x4416f2
    u32[0x47fb64] world_seed_2 = SecondGeneratorNextShort 0x4636e0()     # 0 to 32,767 ; 0x4416f7-0x4416fc
end
# Player types: the local slot becomes human (type 1), and every other slot of type 0 is counted as a computer to place
i32 slot = 0                                                     ; 0x441701-0x441703
while slot < i32[0x47fb48] player_count (signed)                 ; 0x44172b-0x441731
    if slot == local_player                                      ; 0x441705-0x44170b
        u8[records + slot * 0x25e + 0x1] player_type = 1     # signed multiply slot x 0x12f, then x 2 in the address ; 0x44170d-0x441718
    else
        if u8[records + slot * 0x25e + 0x1] == 0, computer_count = computer_count + 1 ; 0x44171a-0x441727
    end
    slot = slot + 1                                              ; 0x44172a
end
# Every slot below the player count: number, 500 credits and the other starting fields
slot = 0                                                         ; 0x441733-0x441735
while slot < player_count (signed)                               ; 0x441793-0x441799
    ptr record = records + slot * 0x25e     # recomputed (imul slot, 0x12f) before each store ; 0x441737
    u8[record + 0x0] player_number = trunc8(slot)                ; 0x44173d
    i32[record + 0xc] credits = 500     # 0x1f4                  ; 0x441740-0x441746
    u8[record + 0x3a] current_research = 0                       ; 0x44174e-0x441754
    u8[record + 0xb] tax_level = 2                               ; 0x441759-0x44175f
    u8[record + 0x2] race = 0xff     # -1: no race chosen yet    ; 0x441764-0x44176a
    u8[record + 0x38] send_message_recipients = 0x7f     # bits of all seven slots ; 0x44176f-0x441775
    if u8[record + 0x1] player_type == 0                         ; 0x44177a-0x441785
        u8[record + 0x1] player_type = 0x7f     # a computer slot still to get its personality type ; 0x441787-0x44178d
    end
    slot = slot + 1                                              ; 0x441792
end
u32[0x499c34] current_tutorial_step = 5                          ; 0x44179b
MusicModeSetStopped 0x44f592()     # stops the music (channel 0) ; 0x4417a5
RaceDialogRun 0x45bcef()     # Select Your Race screen, dialog 9800 (T4)  ; 0x4417aa
current_tutorial_step = 6                                        ; 0x4417af
WorldBuild 0x439737()     # builds the world (F18.2)                   ; 0x4417b9
if u32[0x4dd918] quit_flag == 0                                  ; 0x4417be-0x4417c5
    current_tutorial_step = 7                                    ; 0x4417c7
    LandingStageRun 0x45cd1c()     # landing stage (F29.1): the home territories (record + 6) are chosen here ; 0x4417d1
end
if quit_flag != 0, go to finish                                  ; 0x4417d6-0x4417dd
u32[0x4ed4f8] computer_team_roll = RandomBelowLimit 0x440678(8, 0x47fdef "AiTeam")     # 0 to 7; the label argument is never read ; 0x4417e3-0x4417ef
# Air search from the local player's home for player 1 with a budget of 50: every territory gets player 1's route cost (territory + 0x664), 1000 where not reached
ReachableTerritoriesSearch 0x422f48(0x4f241e + sx16(i16[local_player_record + 0x6]) * 0x6ce, 50, 3, 1, 0x1000)     # start, budget, path mode 3 air, player 1, flag 0x1000 ; 0x4417f4-0x441815
# Computer types: each pass gives the next type of the table row to the unplaced computer slot (from slot 1) whose home has the lowest route cost below 1000
i32 placed = 0                                                   ; 0x44181a
while placed < computer_count (signed)     # tested before the first pass and at the end of each pass ; 0x44181c-0x44181f, 0x4418c4-0x4418c7
    i32 best_cost = 1000                                         ; 0x441825
    i32 best_slot = 0     # 0 = none found                       ; 0x44182a-0x44182c
    i32 candidate = 1     # slot 0 is never looked at            ; 0x44182f-0x441834
    while candidate < player_count (signed)                      ; 0x441873-0x441879
        ptr home = 0x4f241e + sx16(i16[records + candidate * 0x25e + 0x6]) * 0x6ce     # the candidate's home territory record ; 0x441836-0x441847
        if sx8(i8[records + candidate * 0x25e + 0x1]) == 0x7f     # still to get a type ; 0x44184d-0x44185b
            if sx16(i16[home + 0x664]) < best_cost (signed)     # player 1's route cost from the local home; equal costs keep the earlier slot ; 0x44185d-0x441866
                best_cost = sx16(i16[home + 0x664])              ; 0x441868
                best_slot = candidate                            ; 0x44186f
            end
        end
        candidate = candidate + 1                                ; 0x441872
    end
    if best_slot != 0                                            ; 0x44187b-0x44187f
        u8 type = u8[0x4994ac + 56 x computer_count + 7 x u32[0x4ed4f8] computer_team_roll + placed]     # computer type table; 7 x n as (n << 3) - n, wraps ; 0x441881-0x4418a1
        u8[records + best_slot * 0x25e + 0x1] player_type = type     # signed multiply best_slot x 0x12f ; 0x4418a4-0x4418ab
        ComputerPlayerPersonalitySetup 0x4120a4(best_slot)     # copies the personality record of the type and runs its setup (F33.16) ; 0x4418af-0x4418b7
    else
        DebugLogMessageWrite 0x430287(0x47fdf6 "Bad Controller")     # writes a DEBUG.TXT line only; no slot changes ; 0x4418b9-0x4418be
    end
    placed = placed + 1                                          ; 0x4418c3
end
NetworkSynchronizationWait 0x4424e5(turn_number)     # 0 here; the routine never reads it ; 0x4418cd-0x4418d3
if quit_flag != 0, go to finish                                  ; 0x4418d8-0x4418df
# Every slot in use gets its home settlement
slot = 0                                                         ; 0x4418e1-0x4418e3
while slot < player_count (signed)                               ; 0x441917-0x44191d
    if u8[records + slot * 0x25e + 0x1] player_type != 0        ; 0x4418e5-0x4418f0
        ptr home_territory = 0x4f241e + sx16(i16[records + slot * 0x25e + 0x6]) * 0x6ce ; 0x4418f2-0x441903
        HomeSettlementSetup 0x4414c8(slot, home_territory)       ; 0x441909-0x44190b
        TerritoryShrineAndArtifactCheck 0x42306f(home_territory) ; 0x441910-0x441911
    end
    slot = slot + 1                                              ; 0x441916
end
i32[0x478014] current_territory_number = sx16(i16[records + local_player * 0x25e + 0x6])     # the local player's home ; 0x44191f-0x44192e
u32[0x4f243a + current_territory_number * 0x6ce] territory_flags = territory_flags | 1     # territory + 0x1c, bit 0x1; written as current_territory_number x 0x367, then x 2 in the address ; 0x441933-0x44193d
if u32[0x47fb50] random_events_option != 0                       ; 0x441945-0x44194c
    ArtifactsAndNativeShrinesPlacement 0x43c420()                ; 0x44194e
end
finish: i32 result = 0                                           ; 0x441953
return result                                                    ; 0x44195b
frame pop edi; pop esi; pop ebx; pop ecx; pop ecx; pop ebp; ret     # returns result in eax; the caller (0x4430e2) does not read it ; 0x441955-0x44195b
```
