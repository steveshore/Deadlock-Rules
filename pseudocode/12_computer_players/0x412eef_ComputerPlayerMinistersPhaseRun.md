# 0x412eef ComputerPlayerMinistersPhaseRun
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x412eef |
| Name | ComputerPlayerMinistersPhaseRun |
| Range | 0x412eef-0x412f42 83 sha256:38a46cce70f77875fe50ddfbbfaab615fab9fe652f467083674916f555b2d2ad |
| System | 12 |
| File | 12_computer_players/0x412eef_ComputerPlayerMinistersPhaseRun.md |
| Status | written |
| Build order | 0 |
| Tracker | 492 |
| Rules | F33.6 |
| Arguments | stdcall ret 8; player:i32@[ebp+8] (player number); phase:u32@[ebp+0xc] (0 score, 1 orders, 2 follow-up; any other value calls nothing) |
| Returns | none |
| Reads | 0x470be8:i32 minister order, 6 slot numbers (0, 5, 1, 2, 3, 4); slot + 0x2:u32 score routine (the slots reached from 0x4ed54e, player record + 0x42: player x 0x25e; the minister slots start 0x18 further, at + 0x5a, 0x56 bytes each), + 0x6:u32 orders routine, + 0xa:u32 follow-up routine |
| Writes | none |
| Random | none |
| Calls | indirect@0x412f24; indirect@0x412f2b; indirect@0x412f32 |
| Called by | 0x411652 SenatorBobTurn; 0x411957 WilliamTheCoolTurn; 0x411b81 PsychoPsusieTurn; 0x411d33 SpyderTheSpoilerTurn; 0x411f14 TechademusTurn |
| Data | computer_players.json#tables.minister_order |
| Tests |  |

## What it does

Runs one phase for all six ministers in the order Defense, Labor, War, Government, Commerce, Technology (table 0x470be8): each slot's score (phase 0), orders (1) or follow-up (2) routine is called with (player, slot) (spec F33.6 .297342).

## How it is used

Each personality's turn routine calls it three times, with phase 0, 1 and 2. It draws no random number itself; any draws are those of the minister routines it calls, made in the minister order above (their draws are given in their own entries).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x412eef-0x412ef4
i32 player = argument 1                                          ; 0x412ef5
ptr player_record_0x42 = player * 0x25e + 0x4ed54e     # player record + 0x42 (signed product, lower 32 bits kept) ; 0x412ef8-0x412efe
i32 order_index = 0                                              ; 0x412f04
while order_index < 6 (signed)     # tested at the end of each pass; the first pass always runs ; 0x412f36-0x412f39
    ptr slot = i32[0x470be8 + order_index * 4] * 0x56 + player_record_0x42 + 0x18     # minister order 0, 5, 1, 2, 3, 4: Defense, Labor, War, Government, Commerce, Technology; slot at player record + 0x5a ; 0x412f06-0x412f10
    u32 phase = argument 2                                       ; 0x412f13
    if phase == 0     # phase - 1 borrows                        ; 0x412f16-0x412f19
        call through u32[slot + 0x2](player, slot)     # the minister's score routine, stdcall ret 8; then on to the next minister ; 0x412f22-0x412f27
    else if phase == 1                                           ; 0x412f1b
        call through u32[slot + 0x6](player, slot)     # the minister's orders routine; then on to the next minister ; 0x412f29-0x412f2e
    else if phase == 2     # phase - 2 is 0                      ; 0x412f1d-0x412f1e
        call through u32[slot + 0xa](player, slot)     # the minister's follow-up routine ; 0x412f30-0x412f32
    else
        # any other phase calls no routine
        go on to the next minister                               ; 0x412f20
    end
    order_index = order_index + 1                                ; 0x412f35
end
frame pop edi; pop esi; pop ebx; pop ebp; ret 8                  ; 0x412f3b-0x412f3f
```
