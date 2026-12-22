# 0x4401ae RiotsAndDefectionsInTerritory
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4401ae |
| Name | RiotsAndDefectionsInTerritory |
| Range | 0x4401ae-0x440405 599 sha256:6eeaa1cf0c4357d79a230acdbb602211822405373aa963cb27882e104f4d8ae0 |
| System | 5 |
| File | 05_colonists/0x4401ae_RiotsAndDefectionsInTerritory.md |
| Status | written |
| Build order | 8 |
| Tracker | 1367;236 |
| Rules | Formulas 28; F28.1-F28.3; F28.1-F28.4 |
| Arguments | stdcall ret 4; territory:ptr@[ebp+8] (territory record) |
| Returns | none |
| Reads | territory + 0x20:i8 owner (player number, -1 for none); territory + 0x27:i8 morale %; territory + 0x30:i16 population; receiver + 0x20:i8 owner of the receiving territory; receiver + 0x30:u16 population of the receiving territory; 0x4ed50e:i8 player records + 2 race (0x25e-byte records from 0x4ed50c); 0x4b8726:i16 race table row 21 riot threshold (working table 0x4b8600 + 14 x 21, 16-bit value per race); 0x4a1068:ptr race name strings (one 32-bit pointer per race); 0x498be4:ptr technology table (40-byte records; its address plus 40 x technology is passed to 0x44de3b); 0x498bf8:ptr technology table + 0x14 name string of a technology; 0x4dd898:i32 morale components, 0 current morale (filled by 0x43fd2c); 0x4dd8b8:i32 morale components, 8 total before the 0 to 100 and +10 limits (filled by 0x43fd2c) |
| Writes | territory + 0x30:u16 population (less the defecting group); receiver + 0x30:u16 population of the receiving territory (plus the group, 16 bits, no cap) |
| Random | second generator x3 @0x4401e5,0x440220,0x440388 |
| Calls | 0x440114 HappyAndUnhappyColonistIcons; 0x440678 RandomBelowLimit; 0x43fcd5 SuppressionMoraleOfTerritory; 0x43ff99 DefectionTargetTerritory; 0x450fc8 TechnologyToStealPick; 0x437021 EventMessagePost; 0x437118 EventMessagePostWithLogValues; 0x44de3b TechnologyLearn; 0x43fd2c MoraleForecastOfTerritory; 0x440045 RiotEffectsOnTerritory |
| Called by | 0x4404a9 EconomyStepOfTurn |
| Data | races.csv; technologies.csv |
| Tests | T3-0x4401ae-01 |

## What it does

Runs the riots and defections of one settled territory (spec F28.1 to F28.3). A draw below 100 under the suppression total S (0x43fcd5) starts a defection: a group of 1 + a draw below max(100, 100 x unhappy icons), cut to colonists - 50, moves to the territory 0x43ff99 picks (none, or a group of 0 or less, does nothing), with messages 63 and 65, a technology from 0x450fc8 (message 64 when there is one) and 0x44de3b; then nothing else happens there that turn, whether or not anyone moved. Otherwise, only when the morale total 0x4dd8b8 is not above the current morale 0x4dd898 (0x43fd2c): morale below the race's riot threshold gives a (threshold - morale)% riot roll (riot: message 62 and 0x440045 with 50 x unhappy icons killed; else warning message 67), and morale below twice the threshold gives message 66.

## How it is used

Called once per territory by the economy step 0x4404a9, pass L-15 (F23.5); draws of the second generator, in order, per territory: 'Revolt' (always, before the suppression total is worked out); on a defection 'Revolt2' (also when nobody moves in the end), then 'Steal Tech' inside 0x450fc8 only when a group above 0 and a receiving territory exist; with no defection 'Revolt3' only when the morale total is not above the current morale and morale is below the threshold, and on a riot one 'DoRiot' draw per building inside 0x440045. Messages 63 and 64 here, and 61 inside 0x440045, also draw from the first generator when they go to a computer colony on the host (reactions 0x415138, 0x4153dd, called from 0x437021 and 0x437118).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x1c; push ebx; push esi; push edi ; 0x4401ae-0x4401b6
ptr territory = argument 1                                   ; 0x4401b7
if u16[territory + 0x30] == 0, return     # no colonists     ; 0x4401ba-0x4401bf
if sx8(i8[territory + 0x20]) + 1 == 0, return     # owner -1: nobody's ; 0x4401c5-0x4401ca
# i32 happy is local_0x4, i32 unhappy is local_0x8 (filled by the call below)
HappyAndUnhappyColonistIcons 0x440114(territory, address of happy, address of unhappy) ; 0x4401d0-0x4401d9
u32 defection_roll = RandomBelowLimit 0x440678(100, 0x47f9b3 "Revolt")     # 0 to 99 ; 0x4401de-0x4401e5, 0x4401ea
u32 suppression = call 0x43fcd5(territory)     # S: total attack of the units on Suppress Population ; 0x4401ec-0x4401ed
if defection_roll < suppression (unsigned)     # defection (F28.3) ; 0x4401f2-0x4401f4
    i32 icons_times_100 = lower32(unhappy * 100)     # local_0x10 ; 0x4401fa-0x4401fe
    i32 hundred = 100     # local_0x14                       ; 0x440201
    if hundred > icons_times_100 (signed)                    ; 0x440208-0x44020e
        ptr pick = address of hundred                        ; 0x440210
    else                                                     ; 0x440213
        pick = address of icons_times_100                    ; 0x440215
    end
    u32 group_limit = u32[pick]     # max(100, 100 x unhappy icons) ; 0x440218
    i32 group = RandomBelowLimit 0x440678(group_limit, 0x47f9ba "Revolt2") + 1     # local_0xc ; 0x44021a-0x440226
    i32 most_that_may_leave = sx16(i16[territory + 0x30]) - 50     # local_0x18 ; 0x440229-0x440230
    if group < most_that_may_leave (signed)                  ; 0x440233-0x440239
        ptr choice = address of group                        ; 0x44023b
    else                                                     ; 0x44023e
        choice = address of most_that_may_leave              ; 0x440240
    end
    group = i32[choice]     # min(group, colonists - 50)     ; 0x440243-0x440245
    ptr receiver = call 0x43ff99(territory)     # receiving territory of another colony, 0 for none ; 0x440248-0x44024e
    if group <= 0 (signed), return                           ; 0x440250-0x440254
    if receiver == 0, return                                 ; 0x44025a-0x44025c
    i32 loser_race = sx8(i8[0x4ed50e + sx8(i8[territory + 0x20]) * 0x25e])     # player records + 2 race; local_0x1c ; 0x440262-0x440274
    i32 technology = call 0x450fc8(sx8(i8[receiver + 0x20]), sx8(i8[territory + 0x20]))     # a technology the loser knows and the receiver does not, 0 for none ; 0x440277-0x440286
    u16[territory + 0x30] = trunc16(u16[territory + 0x30] - trunc16(group))     # colonists leave ; 0x440288-0x44028c
    u16[receiver + 0x30] = trunc16(u16[receiver + 0x30] + trunc16(group))     # and arrive, with no cap ; 0x440290-0x440294
    i32 receiver_race = sx8(i8[0x4ed50e + sx8(i8[receiver + 0x20]) * 0x25e]) ; 0x44029a-0x4402a4
    # message 63 to the losing colony: (group, territory, race name of the receiver)
    EventMessagePost 0x437021(sx8(i8[territory + 0x20]), 63, group, territory, u32[0x4a1068 + receiver_race * 4], 0) ; 0x440298, 0x4402ac-0x4402be
    # message 65 to the receiving colony: (group, race name of the loser, receiving territory)
    EventMessagePost 0x437021(sx8(i8[receiver + 0x20]), 65, group, u32[0x4a1068 + loser_race * 4], receiver, 0) ; 0x4402c3-0x4402da
    if technology != 0                                       ; 0x4402df-0x4402e1
        # message 64 to the receiving colony: (race name of the loser, technology name); the 7th argument is the technology number
        EventMessagePostWithLogValues 0x437118(sx8(i8[receiver + 0x20]), 64, u32[0x4a1068 + loser_race * 4], u32[0x498bf8 + technology * 40], 0, 0, technology, 0) ; 0x4402e3-0x440305
    end
    # learn the technology; with none (0) this is still called, with the record of technology 0
    ptr technology_record = 0x498be4 + technology * 40     # technology table, 40-byte records ; 0x44030a-0x440312
    call 0x44de3b(sx8(i8[receiver + 0x20]), technology_record) ; 0x440318-0x44031e
    return                                                   ; 0x440323
end
# riot checks (F28.2)
call 0x43fd2c(territory)     # morale forecast; fills the components 0x4dd898 to 0x4dd8b8 ; 0x440328-0x440329
if i32[0x4dd8b8] > i32[0x4dd898] (signed), return     # morale total above current morale: rising, no riot or warning ; 0x44032e-0x440339
i32 morale = sx8(i8[territory + 0x27])                       ; 0x44033f
i32 threshold = sx16(i16[0x4b8726 + sx8(i8[0x4ed50e + sx8(i8[territory + 0x20]) * 0x25e]) * 2])     # race table row 21 riot threshold ; 0x440343-0x440355
if morale < threshold (signed)                               ; 0x44035d-0x44035f
    i32 riot_chance = sx16(i16[0x4b8726 + sx8(i8[0x4ed50e + sx8(i8[territory + 0x20]) * 0x25e]) * 2]) - sx8(i8[territory + 0x27]) ; 0x440361-0x44037f
    u32 riot_roll = RandomBelowLimit 0x440678(100, 0x47f9c2 "Revolt3")     # 0 to 99 ; 0x440381-0x440388
    if riot_roll < riot_chance (unsigned)                    ; 0x44038d-0x44038f
        i32 killed = lower32(unhappy * 50)                   ; 0x440391
        EventMessagePost 0x437021(sx8(i8[territory + 0x20]), 62, territory, killed, 0, 0)     # message 62: riot ; 0x440395-0x4403a2
        call 0x440045(territory, killed)     # colonists die, buildings may be damaged (F28.4) ; 0x4403a7-0x4403a9
    else                                                     ; 0x4403ae
        EventMessagePost 0x437021(sx8(i8[territory + 0x20]), 67, territory, 0, 0, 0)     # message 67: warning ; 0x4403b0-0x4403be
    end
    return                                                   ; 0x4403c3
end
if sx8(i8[territory + 0x27]) < sx16(i16[0x4b8726 + sx8(i8[0x4ed50e + sx8(i8[territory + 0x20]) * 0x25e]) * 2]) * 2 (signed) ; 0x4403c5-0x4403e7
    EventMessagePost 0x437021(sx8(i8[territory + 0x20]), 66, territory, 0, 0, 0)     # message 66: very unhappy ; 0x4403e9-0x4403f7
end
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4     # every return goes here ; 0x4403fc-0x440402
```
