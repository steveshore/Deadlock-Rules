# 0x411ea8 TechademusSetup
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x411ea8 |
| Name | TechademusSetup |
| Range | 0x411ea8-0x411f14 108 sha256:31dff680dbf3774f0e481c9c6e39516dd47fe2be55ae5b5938b9cca1151a13d1 |
| System | 12 |
| File | 12_computer_players/0x411ea8_TechademusSetup.md |
| Status | written |
| Build order | 2 |
| Tracker | 469 |
| Rules | F33.16 |
| Arguments | stdcall ret 4; player:i32@[ebp+8] (player number, slot 0 to 6) |
| Returns | none |
| Reads | 0x470a34:first Techademus research list (the address is stored, not read); 0x470a78:second Techademus research list (the address is stored, not read); 0x470ae0:Techademus's own minister weight list (the address is passed, not read) |
| Writes | 0x470c30:i32 research-building cap by player number (7 entries), 5; 0x4b5218:u32 research list address by player number (0 none), 0x470a34 or 0x470a78; 0x4b5234:i32 defense level by player number, 1; 0x4b5250:i32 aggression by player number, 10 (read by no routine); 0x4b534c:u32 extra worker mask by player number, 0x20 |
| Random | first generator x1 @0x411eba |
| Calls | 0x440696 FirstGeneratorNext; 0x412de5 ComputerPlayerMinisterSlotsSet; 0x417774 ComputerPlayerRaceOpeningScriptChoose |
| Called by | ptr@0x470b5c |
| Data | computer_players.json#tables.personality_setup; computer_players.json#tables.research_lists; computer_players.json#tables.minister_weight_lists |
| Tests |  |

## What it does

Techademus's setup (spec F33.16 .364794): research-building cap 5, research list 0x470a34 when bit 0 of a first-generator draw is 0 and 0x470a78 when it is 1, defense level 1, aggression 10, extra worker mask 0x20, the minister slots from his weight list 0x470ae0 (slots not cleared first), then the race's opening script (0x417774).

## How it is used

Reached through the personality record (setup pointer at 0x470b5c) by ComputerPlayerPersonalitySetup 0x4120a4 for a player of type 6. Draw order: its own first-generator draw at 0x411eba first (ComputerPlayerMinisterSlotsSet draws nothing), then the one first-generator draw of ComputerPlayerRaceOpeningScriptChoose at 0x4177a9 when the race is 0 to 6.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                       ; 0x411ea8-0x411eab
i32 player = argument 1     # player number, slot 0 to 6     ; 0x411eac
i32[0x470c30 + player * 4] research_building_cap = 5         ; 0x411eaf
u32 roll = FirstGeneratorNext 0x440696()                     ; 0x411eba
if (roll & 1) == 0     # bit 0 of the low byte                ; 0x411ebf-0x411ec1
    u32[0x4b5218 + player * 4] research_list = 0x470a34     # first Techademus research list (16 technologies); then jumps past the else ; 0x411ec3-0x411ece
else
    u32[0x4b5218 + player * 4] research_list = 0x470a78     # second Techademus research list (9 technologies) ; 0x411ed0
end
i32[0x4b5234 + player * 4] defense_level = 1                 ; 0x411edb
i32[0x4b5250 + player * 4] aggression = 10                   ; 0x411ee6
u32[0x4b534c + player * 4] extra_worker_mask = 0x20          ; 0x411ef1
ComputerPlayerMinisterSlotsSet 0x412de5(player, 0x470ae0, 0)     # Techademus's own minister weight list; slots not cleared first ; 0x411efc-0x411f04
ComputerPlayerRaceOpeningScriptChoose 0x417774(player)     # the race's opening script ; 0x411f09-0x411f0a
frame pop ebx; pop ebp; ret 4                                ; 0x411f0f-0x411f11
```
