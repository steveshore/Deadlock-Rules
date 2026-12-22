# 0x4140a9 ComputerPlayerEnemyAndTaskForceKindChoose
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4140a9 |
| Name | ComputerPlayerEnemyAndTaskForceKindChoose |
| Range | 0x4140a9-0x4143c0 791 sha256:29172fa8b3438c00994f4a0fe85011e54c4c0240cf65b96542913537d97a04e4 |
| System | 12 |
| File | 12_computer_players/0x4140a9_ComputerPlayerEnemyAndTaskForceKindChoose.md |
| Status | written |
| Build order | 1 |
| Tracker | 503 |
| Rules | F33.15 |
| Arguments | stdcall ret 0x10; player:i32@[ebp+8] (player number 0 to 6); ghosts:i32@[ebp+0xc] (not 0 forces a Ghosts choice; the re-choice 0x41e2a8 passes the player's Ghosts flag 0x4b85e4, the personalities pass 0); kind:ptr@[ebp+0x10] (32-bit result: task force kind 3 Attack, 9 Ghosts or 4 Colonize Cont., 0 when no player is found); continent:ptr@[ebp+0x14] (32-bit result: continent number, written only in pass 3 for a candidate on a continent with unowned territories; the personalities 0x411957 and 0x411d33 pass the same variable as kind) |
| Returns | i32@eax the chosen player 0 to 6, or -1 when no pass finds one |
| Reads | 0x47fb48:u32 player count (unsigned divisor of the draw, signed loop bound); 0x47fb5c:u8 computer flags (bit 0x40: computers ally against humans); 0x47fb68:i16 territory count; 0x4b526c:i32 diplomacy odds, 7 x 7 x 32-bit at 28 x player + 4 x other player; 0x4b8f78:continent records, 32 x 0x14e bytes, continent c at 0x4b8f78 + 0x14e x c (the address is used as a number): + 0x0 i16 continent number, + 0x10 i16 other players' territories, + 0x12 i16 the viewer's territories, + 0x18 i32 level per player (7 x 4 bytes); 0x4b8f88:i16 continent records + 0x10 other players' territories (indexed by continent); 0x4b8f8c:u16 continent records + 0x14 unowned territories (indexed by continent); 0x4b8f90:i32 continent records + 0x18 level per player (0x4b8f78 + 0x14e x continent + 0x18 + 4 x player); 0x4ed50d:i8 player records + 1 player type (0x25e-byte records from 0x4ed50c); 0x4f241e:territory records, 0x6ce bytes each (the address is used as a number: end of the territory loop at record territory count); 0x4f2aec:territory record 1 (the address is used as a number: start of the territory loop); territory+0x20:i8 owner; territory+0x7e:u8 world cell count (0 = not in use); 0x571db4:i32 continent count |
| Writes | 0x4b85e4:u32 Ghosts flag per player (7 x 32-bit at 4 x player): 1 when the choice is for a Ghosts task force, else 0; [kind]:u32 task force kind (0 first, then 3, 9 or 4 when a player is found); [continent]:u32 continent number (pass 3 only) |
| Random | first generator x1 @0x4140d5; first generator xN @0x4141c4,0x414296 loop |
| Calls | 0x455c5c SpyMissionAllowedForPlayerAndUnitType; 0x440696 FirstGeneratorNext; 0x41f30c ComputerPlayerTerritoryNeighborRivalFind |
| Called by | 0x411957 WilliamTheCoolTurn; 0x411ab0 PsychoPsusieWarStep; 0x411d33 SpyderTheSpoilerTurn; 0x41e2a8 ComputerTaskForceEnemyChooseAgain |
| Data | none |
| Tests | T3-0x4140a9-01 |

## What it does

Picks the player that computer player p goes to war against (spec F33.15 Enemy choice): first sets p's Ghosts flag and the attack kind (9 Ghosts when the ghosts argument is not 0, or when unit type 1 may take the Spy mission and a draw & 3 is 0; else 3 Attack), then runs up to three passes, each keeping the candidate with the strictly lowest diplomacy odds 0x4b526c[p][q] below 10,000 (with computer flag 0x40 only players of type below 3 count): pass 1 the rival bordering each territory of p in use (0x41f30c), pass 2 players of level 5 or more on continents where p and others hold territories, pass 3 the same on continents where others hold territories and p's level is at least 1, with kind 4 and the continent written out when that continent has unowned territories. The first pass that finds a player writes the kind and returns that player; -1 when none does.

## How it is used

Draw order (its own draws only; 0x455c5c and 0x41f30c draw none): one draw at 0x4140d5 when the ghosts argument is 0 and 0x455c5c(p, 1) is not 0; then, only when pass 1 finds nobody, one draw per continent that passes pass 2's test, in continent order; then, only when pass 2 finds nobody, one draw per continent that passes pass 3's test, in continent order. Each continent draw picks the first candidate of a circle over the players (draw % player count), so among equal odds the first met in that circle wins.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x10; push ebx; push esi; push edi ; 0x4140a9-0x4140b1
i32 player = argument 1                                      ; 0x4140b2
i32 best_player = -1                                         ; 0x4140b5
i32 best_odds = 10000                                        ; 0x4140bc
i32 use_ghosts = (argument 2 != 0)     # ghosts: not 0 forces a Ghosts choice ; 0x4140c3-0x4140c7
if use_ghosts == 0 and SpyMissionAllowedForPlayerAndUnitType 0x455c5c(player, 1) != 0     # unit type 1, Laser Squad, may take the Spy mission ; 0x4140c9-0x4140d3
{
    u32 draw = FirstGeneratorNext 0x440696()                 ; 0x4140d5
    use_ghosts = ((draw & 3) == 0)     # 1 chance in 4       ; 0x4140da-0x4140dc
}
if use_ghosts != 0                                           ; 0x4140de
{
    u32[0x4b85e4 + player * 4] = 1     # Ghosts flag of the player ; 0x4140de
    i32 attack_kind = 9                # Ghosts               ; 0x4140e9-0x4140f0
}
else
{
    u32[0x4b85e4 + player * 4] = 0     # Ghosts flag of the player ; 0x4140f2-0x4140f4
    attack_kind = 3                    # Attack               ; 0x4140fb
}
ptr kind_out = argument 3                                    ; 0x414102
u32[kind_out] = 0                                            ; 0x414105-0x414107

# Pass 1: rivals bordering the player's territories
ptr territory = 0x4f2aec     # territory record 1         ; 0x414109-0x41410e
while territory <= 0x4f241e + sx16(i16[0x47fb68]) * 0x6ce (unsigned)     # territory records 1 to the territory count; 0x47fb68 territory count ; 0x41417b-0x414190
{
    if sx8(i8[territory + 0x20]) == player and u8[territory + 0x7e] != 0     # owner; world cell count (0 = not in use) ; 0x414110-0x41411c
    {
        i32 rival = ComputerPlayerTerritoryNeighborRivalFind 0x41f30c(player, territory) ; 0x41411e-0x414125
        if rival != -1                                       ; 0x414127-0x41412a
        {
            if i32[0x4b526c + player * 28 + rival * 4] < best_odds (signed)     # diplomacy odds of the player toward the rival ; 0x41412c-0x414140
            {
                if (u8[0x47fb5c] & 0x40) == 0 or sx8(i8[0x4ed50d + rival * 0x25e]) < 3 (signed)     # computer flags bit 0x40 (computers ally against humans): only a player of type below 3 counts ; 0x414142-0x41415c
                {
                    best_odds = i32[0x4b526c + player * 28 + rival * 4] ; 0x41415e-0x41416f
                    best_player = rival                      ; 0x414172
                }
            }
        }
    }
    territory = territory + 0x6ce                            ; 0x414175
}
if best_player != -1                                         ; 0x414196-0x41419a
{
    u32[argument 3] = attack_kind                            ; 0x41419c-0x4141a2
    return best_player                                       ; 0x4141a4-0x4141a7
}

# Pass 2: players of level 5 or more on continents where the player and others hold territories
ptr continent = 0x4b8f78     # continent record 0         ; 0x4141ac-0x4141b1
while sx16(i16[continent + 0x0]) < i32[0x571db4] (signed)     # the record's continent number below the continent count ; 0x41423e-0x414247
{
    if i16[continent + 0x12] > 0 and i16[continent + 0x10] > 0 (signed)     # the viewer's territories; other players' territories ; 0x4141b6-0x4141c2
    {
        u32 draw = FirstGeneratorNext 0x440696()             ; 0x4141c4
        u32 first_candidate = draw % u32[0x47fb48]     # unsigned remainder by the player count ; 0x4141c9-0x4141d1
        i32 candidate = first_candidate                      ; 0x4141d3
        while candidate != first_candidate     # tested at the end of each pass; the first pass always runs ; 0x414234-0x414236
        {
            if i32[continent + 0x18 + candidate * 4] >= 5 (signed) and candidate != player     # level of the candidate on the continent ; 0x4141d5-0x4141de
            {
                if i32[0x4b526c + player * 28 + candidate * 4] < best_odds (signed) ; 0x4141e0-0x4141f4
                {
                    if (u8[0x47fb5c] & 0x40) == 0 or sx8(i8[0x4ed50d + candidate * 0x25e]) < 3 (signed) ; 0x4141f6-0x414210
                    {
                        best_odds = i32[0x4b526c + player * 28 + candidate * 4] ; 0x414212-0x414223
                        best_player = candidate              ; 0x414226
                    }
                }
            }
            candidate = candidate + 1                        ; 0x414229
            if candidate >= i32[0x47fb48] (signed), candidate = 0     # player count ; 0x41422a-0x414232
        }
    }
    continent = continent + 0x14e                            ; 0x414238
}
if best_player != -1                                         ; 0x41424d-0x414251
{
    u32[argument 3] = attack_kind                            ; 0x414253-0x414259
    return best_player                                       ; 0x41425b-0x41425e
}

# Pass 3: players of level 5 or more on continents where the player has a level and others hold territories
# result_kind (local_0x4) is not set before this pass; it is set with every new best below, and it is read (0x4143a7) only when best_player is not -1, which can only come from this pass, since passes 1 and 2 return when they set best_player: so it is always set when read
i32 continent_number = 0                                     ; 0x414263-0x414265
while continent_number < i32[0x571db4] (signed)              # continent count ; 0x414395-0x41439b
{
    if i16[0x4b8f88 + continent_number * 0x14e] > 0 and i32[0x4b8f90 + continent_number * 0x14e + player * 4] >= 1 (signed)     # other players' territories; the player's level on the continent ; 0x41426a-0x414290
    {
        u32 draw = FirstGeneratorNext 0x440696()             ; 0x414296
        u32 first_candidate = draw % u32[0x47fb48]     # unsigned remainder by the player count ; 0x41429b-0x4142a3
        i32 candidate = first_candidate                      ; 0x4142a5
        while candidate != first_candidate     # tested at the end of each pass; the first pass always runs ; 0x41438c-0x41438e
        {
            if i32[0x4b8f90 + continent_number * 0x14e + candidate * 4] >= 5 (signed) and candidate != player ; 0x4142a7-0x4142c0
            {
                if u16[0x4b8f8c + continent_number * 0x14e] == 0     # no unowned territories on the continent ; 0x4142c6-0x4142d5
                {
                    if i32[0x4b526c + player * 28 + candidate * 4] < best_odds (signed) ; 0x4142d7-0x4142eb
                    {
                        if (u8[0x47fb5c] & 0x40) == 0 or sx8(i8[0x4ed50d + candidate * 0x25e]) < 3 (signed) ; 0x4142f1-0x41430b
                        {
                            best_odds = i32[0x4b526c + player * 28 + candidate * 4] ; 0x41430d-0x41431e
                            best_player = candidate          ; 0x414321
                            i32 result_kind = attack_kind    ; 0x414324-0x41432a
                        }
                    }
                }
                else
                {
                    if i32[0x4b526c + player * 28 + candidate * 4] < best_odds (signed) ; 0x41432c-0x414340
                    {
                        if (u8[0x47fb5c] & 0x40) == 0 or sx8(i8[0x4ed50d + candidate * 0x25e]) < 3 (signed) ; 0x414342-0x41435c
                        {
                            best_odds = i32[0x4b526c + player * 28 + candidate * 4] ; 0x41435e-0x41436f
                            best_player = candidate          ; 0x414372
                            result_kind = 4                  # Colonize Cont. ; 0x414375
                            u32[argument 4] = continent_number     # kept even if a later candidate of another kind wins ; 0x41437c-0x41437f
                        }
                    }
                }
            }
            candidate = candidate + 1                        ; 0x414381
            if candidate >= i32[0x47fb48] (signed), candidate = 0     # player count ; 0x414382-0x41438a
        }
    }
    continent_number = continent_number + 1                  ; 0x414394
}
if best_player != -1                                         ; 0x4143a1-0x4143a5
{
    u32[argument 3] = result_kind                            ; 0x4143a7-0x4143ad
    return best_player                                       ; 0x4143af-0x4143b2
}
return -1                                                    ; 0x4143b4
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0x10 ; 0x4143b7-0x4143bd
```
