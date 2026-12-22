# 0x411c9d PsychoPsusieSetup
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x411c9d |
| Name | PsychoPsusieSetup |
| Range | 0x411c9d-0x411ce6 73 sha256:90eb64c4634b9a95932ee3ea9ea40eba3cba97a4b14e69c1a685f67bce59ad0c |
| System | 12 |
| File | 12_computer_players/0x411c9d_PsychoPsusieSetup.md |
| Status | written |
| Build order | 2 |
| Tracker | 466 |
| Rules | F33.16 |
| Arguments | stdcall ret 4; player:i32@[ebp+8] (player number, slot 0 to 6) |
| Returns | none |
| Reads | 0x470940:Psycho Psusie's own minister weight list (the address is passed, not read) |
| Writes | 0x470c30:i32 research-building cap by player number (7 entries), 4; 0x4b5218:u32 research list address by player number, 0 (none); 0x4b5234:i32 defense level by player number, -1; 0x4b5250:i32 aggression by player number, 70 (read by no routine) |
| Random | none |
| Calls | 0x412de5 ComputerPlayerMinisterSlotsSet; 0x417774 ComputerPlayerRaceOpeningScriptChoose |
| Called by | ptr@0x470b44 |
| Data | computer_players.json#tables.personality_setup; computer_players.json#tables.minister_weight_lists |
| Tests |  |

## What it does

Psycho Psusie's setup (spec F33.16 .364794): research-building cap 4, no research list, defense level -1, aggression 70, the minister slots from her weight list 0x470940 with each slot cleared to 0 first, then the race's opening script (0x417774).

## How it is used

Reached through the personality record (setup pointer at 0x470b44) by ComputerPlayerPersonalitySetup 0x4120a4 for a player of type 5. Draw order: no draw of its own; ComputerPlayerRaceOpeningScriptChoose draws one first-generator number at 0x4177a9 when the race is 0 to 6.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                       ; 0x411c9d-0x411ca0
i32 player = argument 1     # player number, slot 0 to 6     ; 0x411ca1
i32[0x470c30 + player * 4] research_building_cap = 4         ; 0x411ca4
u32[0x4b5218 + player * 4] research_list = 0     # no research list ; 0x411caf-0x411cb1
i32[0x4b5234 + player * 4] defense_level = -1     # 0xffffffff ; 0x411cb8
i32[0x4b5250 + player * 4] aggression = 70                   ; 0x411cc3
ComputerPlayerMinisterSlotsSet 0x412de5(player, 0x470940, 1)     # Psycho Psusie's own minister weight list; each slot cleared to 0 first ; 0x411cce-0x411cd6
ComputerPlayerRaceOpeningScriptChoose 0x417774(player)     # the race's opening script ; 0x411cdb-0x411cdc
frame pop ebx; pop ebp; ret 4                                ; 0x411ce1-0x411ce3
```
