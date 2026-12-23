# 0x453338 VictoryCityCenterCheck
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x453338 |
| Name | VictoryCityCenterCheck |
| Range | 0x453338-0x4536d5 925 sha256:919f935c9d379c999ad7175a6e02908bd1b387176043a8c057ba2d0514622a25 |
| System | 11 |
| File | 11_victory/0x453338_VictoryCityCenterCheck.md |
| Status | written |
| Build order | 25 |
| Tracker | 1846;217 |
| Rules | Formulas 25; 34 + F25.3 |
| Arguments | cdecl, none |
| Returns | none |
| Reads | 0x4dd918:u32 quit flag; 0x47fb48:i32 player count; 0x47fabc:u32 TEN mode; 0x4dd920:u32 local player; 0x57e854-0x57e870:i32 finished City Center count per colony slot (7, from 0x453109); 0x57e870:i32 City Center victory target; 0x57e874-0x57e882:u16 reached the target last turn mark per colony slot (7); 0x57e882-0x57e890:u16 has won mark per colony slot (7); 0x4a7590-0x4a75ac:u32 territory count per colony slot (7, from 0x453109); 0x4ed50c+0x1:u8 player type, player records of 0x25e bytes (0 = empty slot or out of the game); 0x4ed50c+0x2:i8 race, player records of 0x25e bytes; 0x4a1068:ptr race name strings (one 32-bit pointer per race); 0x479338:u32 version limits routine (0x42fdf4 in the full version); 0x4ed500:i32 turn number; 0x47fab0:u32 connection kind (-1 no network); 0x574950:ptr TenAddStringParam of the network library; 0x57495c:ptr TenPlayerState of the network library; 0x4a75ac:text 'myCities' (the address is passed); 0x4a75b5:text ', ' (the address is passed); 0x4a75b8:text 'winner' (the address is passed); 0x4a75bf:text 'y' (the address is passed); 0x4a75c1:text 'n' (the address is passed) |
| Writes | 0x57e874-0x57e882:u16 reached the target last turn mark per colony slot (set to 1 or 0); 0x57e882-0x57e890:u16 has won mark per colony slot (set to 1 for each winner and for a conquest winner); 0x57e850:u32 game won flag (set to 1 on one winner); 0x57e870:i32 City Center victory target (set to the top count + 1 on a tie); the counts 0x4a7590 and 0x57e854 through 0x453109; the message log through 0x437021 and 0x437118; colonies removed through 0x4532b2 and 0x45318c |
| Random | none |
| Calls | 0x453109 VictoryTerritoryAndCityCenterCount; 0x4635dc; indirect@0x4533c4; indirect@0x4533d1; 0x45f37c; 0x437021 EventMessagePost; 0x4532b2 ColonyEliminationWithMessage; indirect@0x45358f; indirect@0x45359c; 0x437118 EventMessagePostWithLogValues; 0x45318c ColonyEliminationRemoveEverything |
| Called by | 0x442dd1 MainRoutineAndTurnLoop |
| Data | none |
| Tests | T3-0x453338-01 |

## What it does

The victory check of every turn (spec F25.3 .438872, Formulas 34 .90461), skipped while quitting or with one player: it recounts territories and City Centers (0x453109), then in one pass over the 7 slots marks each colony at or above the target and not below the best count so far (a colony already marked last turn becomes a winner, its race name added to the winners' list), clears the mark of the others, and eliminates (0x4532b2) every colony with no counted territory, or the local one in the limited version at turn 40 after message 96; the colonies left with territories are counted. One colony left wins by conquest; one winner sets the game won flag 0x57e850 and posts message 94 (the local player won) or 93 (the winners' names and the target, while the local colony is in the game); two or more winners eliminate every colony below the top count or without a has-won mark (message 93 for the local colony, 90 for others, then 0x45318c), raise the target to the top count + 1 and post message 95.

## How it is used

Main routine call 67 (step "22", 0x4433ee), once per turn. In TEN mode it also reports the local player's City Center count as 'myCities' each turn and, on one winner, 'winner' y or n, through the network library pointers TenAddStringParam 0x574950 and TenPlayerState 0x57495c (indirect calls at 0x4533c4, 0x4533d1, 0x45358f, 0x45359c). Draws no random number itself; when a colony is eliminated, the relayout 0x4253ce in 0x45318c draws from the first generator when the settlement view is open or, in the isometric world view, when its sound tick draws for the music (0x432f5a, 0x44e7fa, 0x44f5a3: the next track, or the wait after one, 0x44f62f).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x35c; push ebx; push esi; push edi ; 0x453338-0x453343
# stack buffers: number_text [ebp-0x25c] (0x50 bytes), ten_parameters [ebp-0x20c] (256 bytes), winner_names [ebp-0x10c] (256 bytes), ten_result_parameters [ebp-0x35c] (256 bytes)
i32 colonies_alive = 0     # colonies with territories that stay in the game ; 0x453344-0x453346
i32 winners = 0     # colonies that qualify for the City Center victory this turn ; 0x453349
i32 last_alive = 0     # slot of the last colony counted in colonies_alive ; 0x45334b-0x45334d
i32 winner = -1     # slot of the last winner                    ; 0x453350
i32 best = 0     # highest City Center count at or above the target seen so far in slot order ; 0x453357
u8 winner_names[0] = 0     # empty text                          ; 0x453359
if u32[0x4dd918] != 0, go to done     # quit flag                ; 0x453360-0x453367
if i32[0x47fb48] <= 1 (signed), go to done     # player count    ; 0x45336d-0x453374
VictoryTerritoryAndCityCenterCount 0x453109()     # fills 0x4a7590 territory counts and 0x57e854 City Center counts ; 0x45337a
if u32[0x47fabc] != 0     # TEN mode: report the local player's City Center count ; 0x45337f-0x453386
    u8 ten_parameters[0] = 0                                     ; 0x453388
    call 0x4635dc(i32[0x57e854 + u32[0x4dd920] * 4], address of number_text, 10)     # C runtime ltoa: the local player's City Center count as decimal text ; 0x45338f-0x4533a9
    call through u32[0x574950](address of ten_parameters, 0x100, 0x4a75ac "myCities", address of number_text)     # TenAddStringParam of the network library ; 0x4533ac-0x4533c4
    call through u32[0x57495c](address of ten_parameters)     # TenPlayerState of the network library ; 0x4533ca-0x4533d1
end
i32 colony = 0                                                   ; 0x4533d7
while colony < 7 (signed)     # tested at the end of each pass; the first pass always runs ; 0x453520-0x453523
    if i32[0x57e854 + colony * 4] >= i32[0x57e870] (signed) and i32[0x57e854 + colony * 4] >= best (signed)     # at or above the target and not below the best so far ; 0x4533d9-0x4533f3
        if u16[0x57e874 + colony * 2] != 0     # reached the target last turn: the colony qualifies ; 0x4533f9-0x453402
            if winners == 0                                      ; 0x453408-0x45340a
                # inline strcpy (repne scasb, rep movsd, rep movsb; edi saved and restored around it): copy the race name with its ending zero byte
                winner_names = text at u32[0x4a1068 + sx8(i8[0x4ed50e + colony * 0x25e]) * 4]     # race name string of the colony's race ; 0x45340c-0x453448
            else
                call 0x45f37c(address of winner_names, 0x4a75b5 ", ")     # C runtime strcat ; 0x45344a-0x45345b
                call 0x45f37c(address of winner_names, u32[0x4a1068 + sx8(i8[0x4ed50e + colony * 0x25e]) * 4])     # strcat the race name ; 0x45345e-0x45347f
            end
            winners = winners + 1                                ; 0x453482
            u16[0x57e882 + colony * 2] = 1     # has-won mark    ; 0x453483
            winner = colony                                      ; 0x45348d-0x453490
        else
            u16[0x57e874 + colony * 2] = 1     # reached the target this turn; qualifies if it still holds it next turn ; 0x453492
        end
        best = i32[0x57e854 + colony * 4]                        ; 0x45349c-0x4534a3
    else
        u16[0x57e874 + colony * 2] = 0     # loses its reached-the-target mark ; 0x4534a5
    end
    if u8[0x4ed50d + colony * 0x25e] != 0 and u32[0x4a7590 + colony * 4] != 0     # player type not 0 and the colony owns a counted territory ; 0x4534af-0x4534c7
        if colony == u32[0x4dd920] and u32[0x479338] != 0x42fdf4 and (i32[0x4ed500] < 0 or i32[0x4ed500] >= 40) and u32[0x47fab0] == -1     # local colony, limited version (the getter is not the full version's 0x42fdf4), turn number below 0 or at least 40 (signed), no network ; 0x4534c9-0x4534f7
            EventMessagePost 0x437021(colony, 96, 0, 0, 0, 0)     # post message 96 to the local player ; 0x4534f9-0x453504
            ColonyEliminationWithMessage 0x4532b2(colony)        ; 0x453509-0x45350f
        else
            colonies_alive = colonies_alive + 1                  ; 0x453511
            last_alive = colony                                  ; 0x453514-0x453517
        end
    else
        ColonyEliminationWithMessage 0x4532b2(colony)     # no counted territory (or an empty slot, which 0x4532b2 skips) ; 0x453519-0x45351a
    end
    colony = colony + 1                                          ; 0x45351f
end
if colonies_alive == 1     # conquest: the one colony left with territories wins ; 0x453529-0x45352d
    winners = 1                                                  ; 0x45352f
    u16[0x57e882 + last_alive * 2] = 1     # has-won mark        ; 0x453534-0x453537
    winner = last_alive                                          ; 0x453541-0x453544
end
if winners == 0, go to done                                      ; 0x453547-0x453549
winners = winners - 1                                            ; 0x45354f
if winners == 0     # exactly one winner (the decrement sets the zero flag) ; 0x453550
    if u32[0x47fabc] != 0     # TEN mode: report whether the local player won ; 0x453556-0x45355d
        u8 ten_result_parameters[0] = 0                          ; 0x45355f
        if winner == u32[0x4dd920]                               ; 0x453566-0x45356f
            ptr won_text = 0x4a75bf "y"                          ; 0x453571-0x453576
        else
            won_text = 0x4a75c1 "n"                              ; 0x453578
        end
        call through u32[0x574950](address of ten_result_parameters, 0x100, 0x4a75b8 "winner", won_text)     # TenAddStringParam ; 0x45357d-0x45358f
        call through u32[0x57495c](address of ten_result_parameters)     # TenPlayerState ; 0x453595-0x45359c
    end
    u32[0x57e850] = 1     # game won flag                        ; 0x4535a2
    if winner == u32[0x4dd920]                                   ; 0x4535ac-0x4535b5
        EventMessagePost 0x437021(u32[0x4dd920], 94, 0, 0, 0, 0)     # post message 94 to the local player (victory) ; 0x4535b7-0x4535c7
        go to done                                               ; 0x4535cc
    end
    if u8[0x4ed50d + u32[0x4dd920] * 0x25e] != 0     # the local colony is still in the game ; 0x4535d1-0x4535e3
        EventMessagePost 0x437021(u32[0x4dd920], 93, address of winner_names, u32[0x57e870], 0, 0)     # post message 93: the winners' race names and the target ; 0x4535e9-0x453602
    end
    go to done                                                   ; 0x453607
end
# two or more winners: the City Center tie (Formulas 34)
colony = 0                                                       ; 0x45360c
while colony < 7 (signed)     # tested at the end of each pass; the first pass always runs ; 0x45368c-0x45368f
    if u8[0x4ed50d + colony * 0x25e] != 0     # player type not 0 ; 0x45360e-0x45361c
        if best > i32[0x57e854 + colony * 4] (signed) or u16[0x57e882 + colony * 2] == 0     # below the top count, or no has-won mark ; 0x45361e-0x453630
            if colony == u32[0x4dd920]                           ; 0x453632-0x453638
                EventMessagePost 0x437021(u32[0x4dd920], 93, address of winner_names, u32[0x57e870], 0, 0)     # post message 93 to the local player; then skip the else ; 0x45363a-0x453658
            else
                EventMessagePostWithLogValues 0x437118(u32[0x4dd920], 90, u32[0x4a1068 + sx8(i8[0x4ed50e + colony * 0x25e]) * 4], 0, 0, 0, colony, 0)     # post message 90 naming the colony's race; log entry +8 = colony ; 0x45365a-0x453680
            end
            ColonyEliminationRemoveEverything 0x45318c(colony)   ; 0x453685-0x453686
        end
    end
    colony = colony + 1                                          ; 0x45368b
end
best = best + 1                                                  ; 0x453695
u32[0x57e870] = best     # the City Center victory target rises to the top count + 1 ; 0x453696
if u8[0x4ed50d + u32[0x4dd920] * 0x25e] != 0     # the local colony is still in the game ; 0x45369c-0x4536ae
    EventMessagePost 0x437021(u32[0x4dd920], 95, address of winner_names, u32[0x57e870], 0, 0)     # post message 95: the winners' race names and the new target ; 0x4536b0-0x4536c9
end
done: frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret ; 0x4536ce-0x4536d4
```
