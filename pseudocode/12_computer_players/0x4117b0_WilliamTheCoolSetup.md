# 0x4117b0 WilliamTheCoolSetup
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4117b0 |
| Name | WilliamTheCoolSetup |
| Range | 0x4117b0-0x4117f7 71 sha256:6d64a1209f165dd53f4bf8470b752778a9688122df7404146df571ad3d74afc5 |
| System | 12 |
| File | 12_computer_players/0x4117b0_WilliamTheCoolSetup.md |
| Status | written |
| Build order | 2 |
| Tracker | 460 |
| Rules | F33.16 |
| Arguments | stdcall ret 4; player:i32@[ebp+8] (player number, slot 0 to 6) |
| Returns | none |
| Reads | 0x4708b0:William the Cool's own minister weight list (the address is passed, not read) |
| Writes | 0x470c30:i32 research-building cap by player number (7 entries), 3; 0x4b5218:u32 research list address by player number, 0 (none); 0x4b5234:i32 defense level by player number, 0; 0x4b5250:i32 aggression by player number, 40 (read by no routine) |
| Random | none |
| Calls | 0x412de5 ComputerPlayerMinisterSlotsSet; 0x417774 ComputerPlayerRaceOpeningScriptChoose |
| Called by | ptr@0x470b2c |
| Data | computer_players.json#tables.personality_setup; computer_players.json#tables.minister_weight_lists |
| Tests |  |

## What it does

William the Cool's setup (spec F33.16 .364794): research-building cap 3, no research list, defense level 0, aggression 40, the minister slots from his weight list 0x4708b0 (slots not cleared first), then the race's opening script (0x417774).

## How it is used

Reached through the personality record (setup pointer at 0x470b2c) by ComputerPlayerPersonalitySetup 0x4120a4 for a player of type 4. Draw order: no draw of its own; ComputerPlayerRaceOpeningScriptChoose draws one first-generator number at 0x4177a9 when the race is 0 to 6.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                       ; 0x4117b0-0x4117b3
i32 player = argument 1     # player number, slot 0 to 6     ; 0x4117b4
i32[0x470c30 + player * 4] research_building_cap = 3         ; 0x4117b7
u32[0x4b5218 + player * 4] research_list = 0     # no research list ; 0x4117c2-0x4117c4
i32[0x4b5234 + player * 4] defense_level = 0                 ; 0x4117cb-0x4117cd
i32[0x4b5250 + player * 4] aggression = 40                   ; 0x4117d4
ComputerPlayerMinisterSlotsSet 0x412de5(player, 0x4708b0, 0)     # William the Cool's own minister weight list; slots not cleared first ; 0x4117df-0x4117e7
ComputerPlayerRaceOpeningScriptChoose 0x417774(player)     # the race's opening script ; 0x4117ec-0x4117ed
frame pop ebx; pop ebp; ret 4                                ; 0x4117f2-0x4117f4
```
