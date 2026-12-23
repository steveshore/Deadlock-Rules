# 0x45318c ColonyEliminationRemoveEverything
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45318c |
| Name | ColonyEliminationRemoveEverything |
| Range | 0x45318c-0x4532b2 294 sha256:ce3149d33a4f830a0e05ef29f4d0825f166a859ba3e11a8913378140fff10fa5 |
| System | 11 |
| File | 11_victory/0x45318c_ColonyEliminationRemoveEverything.md |
| Status | written |
| Build order | 23 |
| Tracker | 1844 |
| Rules | Formulas 25; F25.3 (.438872) |
| Arguments | stdcall ret 4; player:i32@[ebp+8] (player number of the eliminated colony, 0 to 6) |
| Returns | none (eax is left as 0x4253ce left it) |
| Reads | 0x4ed50c+0x1:i8 player type, player records of 0x25e bytes (0 empty slot, 1 local human, 2 other human, -1 unclaimed, 3 to 7 computer); 0x4ed50c:player records of 0x25e bytes (the address is used as a number, for the record passed to 0x428caa); 0x56545e:unit records, 560 of 0x5c bytes (the addresses are used as numbers), + 6 (u8 type, 0 = record free), + 8 (i8 owner); 0x571d9e:end of the unit records (the address is used as a number); 0x47fb68:i16 territory count; 0x4f241e:territory records, 0x6ce bytes each (the address is used as a number); 0x4f2aec:territory record 1 (the address is used as a number); territory + 0x20 (i8 owner), + 0x154 + 32 x square (u32 building anchored on square 0 to 35, 0 for none); 0x47fab0:u32 connection kind (-1 no network); 0x4dd920:u32 local player; 0x57e850:u32 game won flag |
| Writes | territory + 0x30 (u16 population, set to 0), + 0x20 (i8 owner, set to -1) of every territory the colony owns; 0x4ed50c+0x1:i8 player type of the colony (set to 0); 0x4dd928:u32 network game flag (set to 0); 0x47fab0:u32 connection kind (set to -1); 0x47fab8:u32 host player (set to the local player); units, buildings, treasury and stockpiles through 0x4227fb and 0x428caa |
| Random | none |
| Calls | 0x4227fb UnitRemoveWithCargo; 0x428caa BuildingDemolishWithRefund; 0x446dd6 NetworkSessionDropPlayer; 0x4333a0 HumanPlayersCount; 0x441d70 EndTurnOfAllComputerColonies; 0x4253ce MapAreaLayOutAgainAndRedraw |
| Called by | 0x4532b2 ColonyEliminationWithMessage; 0x453338 VictoryCityCenterCheck |
| Data | none |
| Tests | T3-0x45318c-01 |

## What it does

Takes a colony out of the game (spec F25.3 .438872): when its player type is not 0 it removes each of its units with their cargo (0x4227fb), and for each territory it owns (records 1 to the territory count) sets the population to 0 and the owner to -1, then demolishes every building anchored on the 36 squares with the refund of G9 (0x428caa, refund to the eliminated colony's player record and the territory's stockpile); a human colony in a network game leaves it through 0x446dd6, the player type becomes 0, and when another colony was eliminated in a network game, exactly one human is left and the game is not won, the game drops the network inline (network flag 0, connection kind -1, host = local player) and ends every computer colony's turn (0x441d70). Last, in every case, it lays out the map area again and redraws it (0x4253ce), which draws from the first generator when the settlement view is open and, in the isometric world view, when its sound tick draws for the music (0x432f5a, 0x44e7fa, 0x44f5a3: the next track, or the wait after one, 0x44f62f).

## How it is used

Called by 0x4532b2 after its message, and directly by the victory check 0x453338 for each colony eliminated by the City Center tie (Formulas 34), after message 93 or 90.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x45318c-0x453191
i32 player = argument 1     # player number, 0 to 6               ; 0x453192
if u8[0x4ed50c + player * 0x25e + 1] != 0     # player type: 0 is an empty slot, already out of the game ; 0x453195-0x4531a3
{
    # remove every unit of the colony
    ptr unit = 0x56545e     # first unit record                  ; 0x4531a9
    while unit < 0x571d9e (unsigned)     # end of the 560 unit records; tested before the first pass ; 0x4531ae, 0x4531c7-0x4531cd
    {
        if u8[unit + 6] != 0 and player == sx8(i8[unit + 8])     # record in use (type) and owned by the colony ; 0x4531b0-0x4531bc
            UnitRemoveWithCargo 0x4227fb(unit)                    ; 0x4531be-0x4531bf
        unit = unit + 0x5c                                        ; 0x4531c4
    }
    # free every territory of the colony, records 1 to the territory count
    ptr territory = 0x4f2aec     # territory record 1 (0x4f241e + 0x6ce) ; 0x4531cf
    while territory <= 0x4f241e + sx16(i16[0x47fb68]) * 0x6ce (unsigned)     # territory count; tested before the first pass ; 0x4531d4, 0x45321b-0x453230
    {
        if player == sx8(i8[territory + 0x20])     # owner        ; 0x4531d6-0x4531dc
        {
            u16[territory + 0x30] = 0     # population             ; 0x4531de
            u8[territory + 0x20] = 0xff     # owner -1: neutral     ; 0x4531e4
            i32 square = 0                                        ; 0x4531e8
            while square < 36 (signed)     # tested at the end of each pass; the first pass always runs ; 0x45320f-0x453213
            {
                if u32[territory + 0x154 + square * 32] != 0     # a building is anchored on the square ; 0x4531ea-0x4531f7
                    BuildingDemolishWithRefund 0x428caa(0x4ed50c + player * 0x25e, territory, square, 0)     # refund to the eliminated colony's player record ; 0x4531f9-0x45320a
                square = square + 1                               ; 0x45320f
            }
        }
        territory = territory + 0x6ce                             ; 0x453215
    }
    # a human colony in a network game leaves the network game
    if u32[0x47fab0] != -1 and sx8(i8[0x4ed50c + player * 0x25e + 1]) < 3 (signed)     # connection kind; player type 1, 2 or -1 ; 0x453232-0x45324c
        call 0x446dd6(player, 0)     # a human leaves the network game (host change); 0: not the local player leaving ; 0x45324e-0x453251
    u8[0x4ed50c + player * 0x25e + 1] = 0     # player type 0: out of the game ; 0x453256-0x45325c
    # one human left: play on without the network
    if player != u32[0x4dd920] and u32[0x47fab0] != -1     # local player; connection kind ; 0x453264-0x453273
    {
        if HumanPlayersCount 0x4333a0() == 1 and u32[0x57e850] == 0     # game won flag ; 0x453275-0x453284
        {
            u32[0x4dd928] = 0     # network game flag                 ; 0x453286-0x453288
            u32[0x47fab0] = 0xffffffff     # connection kind -1: no network ; 0x45328d
            u32[0x47fab8] = u32[0x4dd920]     # host player = local player ; 0x453297-0x45329c
            call 0x441d70()     # end the turn of every computer colony ; 0x4532a1
        }
    }
}
MapAreaLayOutAgainAndRedraw 0x4253ce()     # lay out the map area again and draw it ; 0x4532a6
frame pop edi; pop esi; pop ebx; pop ebp; ret 4                   ; 0x4532ab-0x4532af
```
