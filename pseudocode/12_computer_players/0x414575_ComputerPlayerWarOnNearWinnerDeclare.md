# 0x414575 ComputerPlayerWarOnNearWinnerDeclare
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x414575 |
| Name | ComputerPlayerWarOnNearWinnerDeclare |
| Range | 0x414575-0x414602 141 sha256:fd12d6230e25ebe1ab360ac44d727213df978101d3ae7119bd125cb9ae39e7ec |
| System | 12 |
| File | 12_computer_players/0x414575_ComputerPlayerWarOnNearWinnerDeclare.md |
| Status | written |
| Build order | 26 |
| Tracker | 508 |
| Rules | F33.16 |
| Arguments | stdcall ret 4; player:i32@[ebp+8] (the computer player, 0 to 6) |
| Returns | i32@eax 1 when a near winner was found (notices sent and war declared, also when already at war with it), else 0 |
| Reads | 0x57e854:i32 finished City Center count per player (7 x 32-bit at 4 x player); 0x57e870:i32 City Center victory target; 0x4ed50d:i8 player records + 1 player type (0x25e-byte records from 0x4ed50c, slots 0 to 6) |
| Writes | none |
| Random | none |
| Calls | 0x42b204 DiplomacyMessageQueueAdd; 0x41447d ComputerPlayerWarDeclare |
| Called by | 0x411652 SenatorBobTurn; 0x411957 WilliamTheCoolTurn |
| Data | none |
| Tests | T3-0x414575-01 |

## What it does

Finds the first player in slot order with more City Centers than the computer player and at least the victory target less 2; when there is one, it sends diplomatic notice kind 3 naming that player to every other slot whose player type is not 0 and below 3 (the human players), declares war on it (0x41447d) and returns 1. Otherwise it returns 0.

## How it is used

Step 1 of Bob's war decision (0x411698; a non-zero result ends the decision) and the first part of William's war step (0x4119d2, result unused). Draw order: no draws of its own; the war declaration 0x41447d draws one first-generator number (0x4144d0) when it declares war, after all the notices; the notice queue 0x42b204 draws none.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi ; 0x414575-0x41457a
i32 player = argument 1     # the computer player, 0 to 6 ; 0x41457b
ptr city_centers = 0x57e854     # City Centers per player, 7 signed 32-bit counts ; 0x41457e
i32 leader = 0                                               ; 0x414583
while leader < 7 (signed)     # tested at the end of each pass; the first pass always runs ; 0x4145f4-0x4145f7
{
    if i32[city_centers + leader * 4] > i32[city_centers + player * 4] (signed)     # more City Centers than the player ; 0x414585-0x41458b
    {
        if i32[city_centers + leader * 4] >= i32[0x57e870] - 2 (signed)     # at least the City Center victory target less 2 ; 0x41458d-0x41459b
        {
            i32 other = 0                                    ; 0x41459d
            while other < 7 (signed)     # tested at the end of each pass; the first pass always runs ; 0x4145e0-0x4145e3
            {
                if i8[0x4ed50d + other * 0x25e] != 0     # player records + 1 player type; 0 is an empty slot (signed product, lower 32 bits kept) ; 0x41459f-0x4145ad
                {
                    if sx8(i8[0x4ed50d + other * 0x25e]) < 3 (signed) and leader != other     # a human player (type 1 or 2; a negative type also passes), not the leader ; 0x4145af-0x4145c4
                    {
                        DiplomacyMessageQueueAdd 0x42b204(player, 1 << other, -1, 3, leader, 0, 0)     # diplomatic notice kind 3 naming the leader (shift wraps) ; 0x4145c6-0x4145da
                    }
                }
                other = other + 1                            ; 0x4145df
            }
            ComputerPlayerWarDeclare 0x41447d(player, leader)     # its result is not looked at ; 0x4145e5-0x4145e7
            return 1                                         ; 0x4145ec-0x4145f1
        }
    }
    leader = leader + 1                                      ; 0x4145f3
}
return 0                                                     ; 0x4145f9
frame pop edi; pop esi; pop ebx; pop ebp; ret 4              ; 0x4145fb-0x4145ff
```
