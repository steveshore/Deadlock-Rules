# 0x420332 ComputerPlayerContinentLevelOfPlayerSet
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x420332 |
| Name | ComputerPlayerContinentLevelOfPlayerSet |
| Range | 0x420332-0x420462 304 sha256:a8fd9a9b38136c61166b8709c71bdb7adcd95afd759d1360b838b265e7d20bc1 |
| System | 12 |
| File | 12_computer_players/0x420332_ComputerPlayerContinentLevelOfPlayerSet.md |
| Status | written |
| Build order | 0 |
| Tracker | 716 |
| Rules | F33.15 |
| Arguments | stdcall ret 0xc; continent:i32@[ebp+8] (continent number c, 0 to 31); player:i32@[ebp+0xc] (player q whose level is set, 0 to 6); viewer:i32@[ebp+0x10] (the computer player whose view is built, used for the seen levels) |
| Returns | none |
| Reads | 0x47fb68:i16 territory count; 0x4f241e:territory records, 0x6ce bytes each, territory n at 0x4f241e + 0x6ce x n (the address is used as a number for the loop end); 0x4f2aec:territory record 1 (the address is used as a number for the loop start); 0x4b8f78:continent records, 32 x 0x14e bytes, continent c at 0x4b8f78 + 0x14e x c (the address is used as a number); 0x4b8f78+0x8:u32 neighbor continent mask (bit n = continent n); 0x4b8f78+0xc:u32 mask of continents two steps away; 0x4b8f78+0x18:i32 level per player (7 x 4 bytes, as cleared by 0x41fe57); 0x4b8f78+0x46:u16 family 9 (City Center) count of the player (family counts + 0x34 + 30 x player + 2 x family); 0x4b8f78+0x4e:u16 family 13 (Housing) count of the player; 0x4b8f78+0x122:i32 unit strength of all units per player (7 x 4 bytes); 0x4b907e:i32 ground and sea unit strength per player of a neighboring continent (0x4b8f78 + 0x106, indexed by continent x 0x14e + 4 x player); territory+0x20:i8 owner (-1 none); territory+0x22:u8 continent number; territory+0x66:i8 seen level per player (7 bytes, 0 to 4); territory+0x5d4:u32 coast mask (bit c = borders continent c); territory+0x5e8:u16 family 7 (Shipyard) count (+ 0x5da + 2 x family) |
| Writes | 0x4b8f78+0x18:i32 level of the player on the continent (record + 0x18 + 4 x player), 1 to 7, or left at 0 |
| Random | none |
| Calls | none |
| Called by | 0x4204d7 ComputerPlayerContinentLevelsOfAllPlayersSet |
| Data | none |
| Tests |  |

## What it does

Sets player q's level on continent c in the viewer's view (continent record + 0x18 + 4q): 7 when q has a City Center on c, else 6 for Housing, else 5 for units on c, else 4 for ground or sea units on a neighboring continent; else, over q's territories the viewer has seen at level 1 or more, 3 at the first one that borders c and has a Shipyard (it stops there), 2 when one borders c, 1 when none has set a level yet and one lies on a continent in c's two-step mask. When nothing applies the level keeps the 0 the reset 0x41fe57 wrote.

## How it is used

Called by the continent levels step 0x4204d7(viewer) for every player q 0 to 6 and every continent c 0 to 31 (continent in the inner loop), in the territory counts 0x4206f5 before each computer player's turn.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x420332-0x420337
i32 player = argument 2     # q, the player whose level is set, 0 to 6 ; 0x420338
i32 continent = argument 1     # c, 0 to 31                      ; 0x42033b
ptr record = 0x4b8f78 + continent * 0x14e     # continent records, 0x14e bytes each ; 0x42033e-0x420344
# record + 0x18 + 4 x player is the level; the reset 0x41fe57 left it 0
if u16[record + 0x34 + 30 * player + 2 * 9] != 0     # family count 9 (City Center) of the player; 0x46 = 0x34 + 18 ; 0x42034a-0x420357
    u32[record + 0x18 + player * 4] = 7                          ; 0x420359
    return                                                       ; 0x420361
end
if u16[record + 0x34 + 30 * player + 2 * 13] != 0     # family count 13 (Housing); 0x4e = 0x34 + 26 ; 0x420366-0x420373
    u32[record + 0x18 + player * 4] = 6                          ; 0x420375
    return                                                       ; 0x42037d
end
if u32[record + 0x122 + player * 4] != 0     # the player's unit strength on this continent ; 0x420382-0x42038a
    u32[record + 0x18 + player * 4] = 5                          ; 0x42038c
    return                                                       ; 0x420394
end
i32 neighbor = 0                                                ; 0x420399
i32 neighbor_bits = u32[record + 0x8]     # neighbor continent mask, bit n = continent n ; 0x42039b
if neighbor_bits != 0                                           ; 0x42039e-0x4203a0
    while neighbor_bits != 0     # tested at the end of each pass; the first pass always runs ; 0x4203c9-0x4203cb
        if (neighbor_bits & 1) != 0                             ; 0x4203a2-0x4203a4
            ptr neighbor_strengths = 0x4b907e + neighbor * 0x14e     # 0x4b907e = continent record + 0x106, ground and sea unit strength per player ; 0x4203a6-0x4203ac
            if u32[neighbor_strengths + player * 4] != 0        ; 0x4203b3-0x4203b7
                u32[record + 0x18 + player * 4] = 4              ; 0x4203b9
                return                                           ; 0x4203c1
            end
        end
        neighbor_bits = neighbor_bits >> 1     # signed shift: bit 31 is copied, so a mask with bit 31 set never reaches 0 ; 0x4203c6
        neighbor = neighbor + 1                                ; 0x4203c8
    end
end
ptr territory = 0x4f2aec     # territory record 1 (territory n at 0x4f241e + 0x6ce x n) ; 0x4203cd
while territory <= 0x4f241e + sx16(i16[0x47fb68]) * 0x6ce (unsigned)     # territories 1 to the territory count; signed product, lower 32 bits kept; the first test is reached by the jump ; 0x4203d2, 0x420440-0x420455
    if sx8(i8[territory + 0x20]) == player     # owner           ; 0x4203d4-0x4203da
        i32 viewer = argument 3                                  ; 0x4203dc
        if sx8(i8[territory + 0x66 + viewer]) - 1 >= 0 (signed)     # the viewer has seen the territory at level 1 or more ; 0x4203df-0x4203e5
            if (u32[territory + 0x5d4] & (1 << continent)) != 0     # coast mask: the territory borders this continent ; 0x4203e7-0x4203f6
                if u16[territory + 0x5e8] != 0     # family count 7 (Shipyard), + 0x5da + 2 x 7 ; 0x4203f8-0x420400
                    u32[record + 0x18 + player * 4] = 3          ; 0x420402
                    return                                       ; 0x42040a
                end
                if u32[record + 0x18 + player * 4] < 2 (signed)  ; 0x42040c-0x420411
                    u32[record + 0x18 + player * 4] = 2     # then on to the next territory ; 0x420413-0x42041b
                end
            else
                if u32[record + 0x18 + player * 4] == 0          ; 0x42041d-0x420422
                    u8 territory_continent = u8[territory + 0x22]     # continent number of the territory ; 0x420424
                    if (u32[record + 0xc] & (1 << (territory_continent & 31))) != 0     # mask of continents two steps away ; 0x420427-0x420431
                        u32[record + 0x18 + player * 4] = 1      ; 0x420433
                    end
                end
            end
        end
    end
    territory = territory + 0x6ce                                ; 0x42043b
end
frame pop edi; pop esi; pop ebx; pop ebp; ret 0xc               ; 0x42045b-0x42045f
```
