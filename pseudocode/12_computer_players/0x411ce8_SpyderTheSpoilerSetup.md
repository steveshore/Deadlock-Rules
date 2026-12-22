# 0x411ce8 SpyderTheSpoilerSetup
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x411ce8 |
| Name | SpyderTheSpoilerSetup |
| Range | 0x411ce8-0x411d33 75 sha256:2eb629f3878daf84e5d9505b7860b77b6ec88974d4e77cbf1931521215325e0e |
| System | 12 |
| File | 12_computer_players/0x411ce8_SpyderTheSpoilerSetup.md |
| Status | written |
| Build order | 2 |
| Tracker | 467 |
| Rules | F33.16 |
| Arguments | stdcall ret 4; player:i32@[ebp+8] (player number, slot 0 to 6) |
| Returns | none |
| Reads | 0x4709b0:Spyder the Spoiler's research list (the address is stored, not read); 0x470a04:Spyder the Spoiler's own minister weight list (the address is passed, not read) |
| Writes | 0x470c30:i32 research-building cap by player number (7 entries), 4; 0x4b5218:u32 research list address by player number (0 none), 0x4709b0; 0x4b5234:i32 defense level by player number, 1; 0x4b5250:i32 aggression by player number, 10 (read by no routine) |
| Random | none |
| Calls | 0x412de5 ComputerPlayerMinisterSlotsSet; 0x417774 ComputerPlayerRaceOpeningScriptChoose |
| Called by | ptr@0x470b74 |
| Data | computer_players.json#tables.personality_setup; computer_players.json#tables.research_lists; computer_players.json#tables.minister_weight_lists |
| Tests |  |

## What it does

Spyder the Spoiler's setup (spec F33.16 .364794): research-building cap 4, research list 0x4709b0, defense level 1, aggression 10, the minister slots from his weight list 0x470a04 (slots not cleared first), then the race's opening script (0x417774).

## How it is used

Reached through the personality record (setup pointer at 0x470b74) by ComputerPlayerPersonalitySetup 0x4120a4 for a player of type 7. Draw order: no draw of its own; ComputerPlayerRaceOpeningScriptChoose draws one first-generator number at 0x4177a9 when the race is 0 to 6.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                       ; 0x411ce8-0x411ceb
i32 player = argument 1     # player number, slot 0 to 6     ; 0x411cec
i32[0x470c30 + player * 4] research_building_cap = 4         ; 0x411cef
u32[0x4b5218 + player * 4] research_list = 0x4709b0     # Spyder the Spoiler's research list (8 technologies) ; 0x411cfa
i32[0x4b5234 + player * 4] defense_level = 1                 ; 0x411d05
i32[0x4b5250 + player * 4] aggression = 10                   ; 0x411d10
ComputerPlayerMinisterSlotsSet 0x412de5(player, 0x470a04, 0)     # Spyder the Spoiler's own minister weight list; slots not cleared first ; 0x411d1b-0x411d23
ComputerPlayerRaceOpeningScriptChoose 0x417774(player)     # the race's opening script ; 0x411d28-0x411d29
frame pop ebx; pop ebp; ret 4                                ; 0x411d2e-0x411d30
```
