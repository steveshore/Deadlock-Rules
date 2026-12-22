# 0x4155b6 ComputerPlayerDiplomaticTauntsSend
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4155b6 |
| Name | ComputerPlayerDiplomaticTauntsSend |
| Range | 0x4155b6-0x415727 369 sha256:b2a1a7650ec80c2eee2487b20c05b2b1ad3df21a2cb972b54681899126c0496d |
| System | 12 |
| File | 12_computer_players/0x4155b6_ComputerPlayerDiplomaticTauntsSend.md |
| Status | written |
| Build order | 23 |
| Tracker | 526 |
| Rules | F33.16; F33.15 |
| Arguments | stdcall ret 8; player:i32@[ebp+8] (the computer player p, 0 to 6); chance:u32@[ebp+0xc] (the personality's taunt chance r: percent for the first roll and 1 in r for the later rolls; Senator Bob 30, William the Cool 50, Psycho Psusie 20, Spyder the Spoiler 70, Techademus 40) |
| Returns | none |
| Reads | 0x4b6904:task-force records, 7 players x 8 records of 0x84 bytes, record i of player p at 0x4b6904 + 0x420 x p + 0x84 x i (the address is used as a number); task force + 0 (u32 kind: 3 Attack, 6 Spy, 12 Pummel), + 0x10 (ptr destination territory, 0 none); 0x4ed50d:i8 player records + 1 player type (0x25e-byte records from 0x4ed50c, by the territory's owner); 0x47fb68:i16 territory count; 0x4f241e:territory records, 0x6ce bytes each, territory n at 0x4f241e + 0x6ce x n (the address is used as a number for the loop end); 0x4f2aec:territory record 1 (the address is used as a number for the loop start); territory + 0x20 (i8 owner, -1 none), + 0x1a (i16 territory number), + 0x66 + p (i8 level at which p has seen the territory), + 0x154 + 32 x square (ptr building, 36 squares, held by the anchor square only); building + 0x4 (i8 building type) |
| Writes | none |
| Random | first generator x1 @0x4155bf; first generator xN @0x415625,0x4156a4,0x4156c3 loop |
| Calls | 0x440696 FirstGeneratorNext; 0x42b204 DiplomacyMessageQueueAdd |
| Called by | 0x411652 SenatorBobTurn; 0x411957 WilliamTheCoolTurn; 0x411b81 PsychoPsusieTurn; 0x411d33 SpyderTheSpoilerTurn; 0x411f14 TechademusTurn |
| Data | none |
| Tests | T3-0x4155b6-01 |

## What it does

Diplomatic taunts (spec F33.16 .359217): a draw of FirstGeneratorNext 0x440696 (first generator, 0 to 32,767) mod 100 (unsigned) must be below r, else nothing; then each of p's 8 task forces in slot order of kind Spy, Attack or Pummel whose destination is owned by a player of type below 3 draws once more, and when that draw mod r (unsigned) is 0 queues notice kind 7 (0x42b204(p, 1 << owner, -1, 7, territory number, 0, 0)) and returns; failing that, each territory 1 to the territory count in map order owned by another player of type below 3 and seen by p at level 3 or more draws once, and when that draw mod r is 0, each of its 36 squares that holds a building draws again and the first draw whose low 3 bits are 0 (1 in 8) queues notice kind 8 (0x42b204(p, 1 << owner, -1, 8, building type, territory number, 0)) and returns. So at most one notice per call; the draws, all of the first generator, are in that order: the mod 100 roll, one mod r roll per qualifying task force, then per qualifying territory one mod r roll followed, when it is 0, by one low-3-bits roll per building square until one hits; 0x42b204 only queues the notice and draws nothing here (its text is drawn when it is shown, F33.15 .343381).

## How it is used

The last step of all five personalities' turn routines (0x411652 Senator Bob r = 30, 0x411957 William the Cool 50, 0x411b81 Psycho Psusie 20, 0x411d33 Spyder the Spoiler 70, 0x411f14 Techademus 40).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi      ; 0x4155b6-0x4155bb
i32 player = argument 1     # the computer player p (edi)        ; 0x4155bc
# argument 2 is the personality's taunt chance r (Bob 30, William 50, Psusie 20, Spyder 70, Techademus 40)
u32 draw = FirstGeneratorNext 0x440696()     # 0 to 32,767       ; 0x4155bf
u32 remainder = draw mod 100     # unsigned div of edx:eax (edx = 0) by ecx = 100; the quotient is not used ; 0x4155c4-0x4155cb
if remainder >= argument 2 (unsigned), go to done     # no taunt this turn ; 0x4155cd-0x4155d0
# pass 1: the player's 8 task-force records
i32 slot = 0     # esi                                           ; 0x4155d6
while slot < 8 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41565d-0x415660
    ptr task_force = player * 0x420 + slot * 0x84 + 0x4b6904     # task-force records; both imul keep the lower 32 bits ; 0x4155d8-0x4155e6
    if u32[task_force + 0] == 6 or u32[task_force + 0] == 3 or u32[task_force + 0] == 0xc     # kind Spy, Attack or Pummel ; 0x4155ec-0x4155f9
        if u32[task_force + 0x10] != 0     # destination territory pointer ; 0x4155fb-0x4155ff
            if sx8(i8[u32[task_force + 0x10] + 0x20]) + 1 != 0     # the destination has an owner (-1 none) ; 0x415601-0x415609
                i32 owner = sx8(i8[u32[task_force + 0x10] + 0x20])     ; 0x41560b-0x41560e
                i32 owner_type = sx8(i8[(owner * 0x12f) * 2 + 0x4ed50d])     # player records + 1 player type; imul keeps the lower 32 bits ; 0x415612-0x415618
                if owner_type < 3 (signed)     # a human-run colony (types below 3) ; 0x415620-0x415623
                    draw = FirstGeneratorNext 0x440696()     # 0 to 32,767 ; 0x415625
                    remainder = draw mod argument 2     # unsigned div of edx:eax (edx = 0); the quotient is not used ; 0x41562a-0x41562c
                    if remainder == 0     # the 1 in r roll      ; 0x41562f-0x415631
                        i32 territory_number = sx16(i16[u32[task_force + 0x10] + 0x1a])     # the destination's territory number ; 0x415633-0x41563e
                        u32 recipients = 1 << u8[u32[task_force + 0x10] + 0x20]     # the owner's bit; the shift uses the low 5 bits of the owner ; 0x41563f-0x415650
                        DiplomacyMessageQueueAdd 0x42b204(player, recipients, -1, 7, territory_number, 0, 0)     # queue diplomatic notice kind 7, invasion of that territory (stdcall; pushed from 0x415633) ; 0x415651-0x415652
                        go to done     # at most one notice per call ; 0x415657
                    end
                end
            end
        end
    end
    slot = slot + 1                                              ; 0x41565c
end
# pass 2: territories 1 to the territory count, in map order
ptr territory = 0x4f2aec     # territory record 1 (ebx)          ; 0x415666
while territory <= 0x4f241e + sx16(i16[0x47fb68]) * 0x6ce (unsigned)     # through the last territory; imul keeps the lower 32 bits; tested first (the code jumps to the test) ; 0x41566b, 0x415705-0x41571a
    if sx8(i8[territory + 0x20]) + 1 != 0     # owned (-1 none)  ; 0x415670-0x415675
        i32 territory_owner = sx8(i8[territory + 0x20])          ; 0x41567b
        if player != territory_owner     # another player's territory ; 0x41567f-0x415681
            i32 territory_owner_type = sx8(i8[(sx8(i8[territory + 0x20]) * 0x12f) * 2 + 0x4ed50d])     # player records + 1 player type; imul keeps the lower 32 bits ; 0x415683-0x41568d
            if territory_owner_type < 3 (signed)     # a human-run colony ; 0x415695-0x415698
                if sx8(i8[territory + player + 0x66]) >= 3 (signed)     # p has seen the territory at level 3 or more ; 0x41569a-0x4156a2
                    draw = FirstGeneratorNext 0x440696()     # 0 to 32,767 ; 0x4156a4
                    remainder = draw mod argument 2     # unsigned div of edx:eax (edx = 0); the quotient is not used ; 0x4156a9-0x4156ab
                    if remainder == 0     # the 1 in r roll      ; 0x4156ae-0x4156b0
                        i32 square = 0     # esi                 ; 0x4156b2
                        while square < 0x24 (signed)     # 36 squares; tested at the end of each pass; the first pass always runs ; 0x4156fa-0x4156fd
                            if u32[territory + (square << 5) + 0x154] != 0     # a building pointer (held by the anchor square only) ; 0x4156b4-0x4156c1
                                draw = FirstGeneratorNext 0x440696()     # 0 to 32,767 ; 0x4156c3
                                if (trunc8(draw) & 7) == 0     # the 1 in 8 roll (low 3 bits of the draw) ; 0x4156c8-0x4156ca
                                    territory_number = sx16(i16[territory + 0x1a])     # territory number ; 0x4156cc-0x4156d2
                                    ptr building = u32[territory + (square << 5) + 0x154]     # esi is shifted in place ; 0x4156d3-0x4156d6
                                    i32 building_type = sx8(i8[building + 0x4])     # building type ; 0x4156dd-0x4156e1
                                    recipients = 1 << u8[territory + 0x20]     # the owner's bit; the shift uses the low 5 bits ; 0x4156e2-0x4156f0
                                    DiplomacyMessageQueueAdd 0x42b204(player, recipients, -1, 8, building_type, territory_number, 0)     # queue diplomatic notice kind 8, complaint about a new building (stdcall; pushed from 0x4156cc) ; 0x4156f1-0x4156f2
                                    go to done     # at most one notice per call ; 0x4156f7
                                end
                            end
                            square = square + 1                  ; 0x4156f9
                        end
                    end
                end
            end
        end
    end
    territory = territory + 0x6ce     # next territory record    ; 0x4156ff
end
done: frame pop edi; pop esi; pop ebx; pop ebp; ret 8            ; 0x415720-0x415724
```
