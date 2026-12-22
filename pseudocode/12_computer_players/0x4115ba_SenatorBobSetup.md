# 0x4115ba SenatorBobSetup
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4115ba |
| Name | SenatorBobSetup |
| Range | 0x4115ba-0x411652 152 sha256:1e936161e9a17e3be29a0bf0bf174e98ac2f3c8f8d6ee368b035dddad5152173 |
| System | 12 |
| File | 12_computer_players/0x4115ba_SenatorBobSetup.md |
| Status | written |
| Build order | 2 |
| Tracker | 458 |
| Rules | F33.16 |
| Arguments | stdcall ret 4; player:i32@[ebp+8] (player number, slot 0 to 6) |
| Returns | none |
| Reads | 0x4ed50e:i8 player records + 2 race (0x25e-byte records from 0x4ed50c); 0x47071c:Senator Bob's research list (the address is stored, not read); 0x4707b4:Senator Bob's own minister weight list (the address is passed, not read); 0x470814:Senator Bob's own opening script (the address is stored, not read) |
| Writes | 0x470c30:i32 research-building cap by player number (7 entries), 2; 0x4b5218:u32 research list address by player number (0 none), 0x47071c; 0x4b5234:i32 defense level by player number, 0; 0x4b5250:i32 aggression by player number, 40 (read by no routine); 0x4b56fc:i32 opening script running flag per player, 7 (own-script path only: 1 for a race 0 to 6, else 0); 0x4b56c4:u32 opening script position per player, 7 (own-script path, race 0 to 6: 0x470814) |
| Random | first generator x1 @0x4115f8 |
| Calls | 0x412de5 ComputerPlayerMinisterSlotsSet; 0x440696 FirstGeneratorNext; 0x417774 ComputerPlayerRaceOpeningScriptChoose |
| Called by | ptr@0x470b14 |
| Data | computer_players.json#tables.personality_setup; computer_players.json#tables.research_lists; computer_players.json#tables.minister_weight_lists; computer_players.json#tables.bob_opening_script |
| Tests |  |

## What it does

Senator Bob's setup (spec F33.16 .364794): research-building cap 2, research list 0x47071c, defense level 0, aggression 40 and the minister slots from his weight list 0x4707b4 (slots not cleared first). Then on a draw whose bit 0 is 0 it chooses the race's opening script (0x417774); otherwise it starts his own script 0x470814 for a race 0 to 6 (the script index 0x4b56e0 is left as it was), and no script for any other race.

## How it is used

Reached through the personality record (setup pointer at 0x470b14) by ComputerPlayerPersonalitySetup 0x4120a4 for a player of type 3. Draw order: its own first-generator draw at 0x4115f8 first (ComputerPlayerMinisterSlotsSet draws nothing), then, only when bit 0 of that number is 0 and the race is 0 to 6, the one first-generator draw of ComputerPlayerRaceOpeningScriptChoose at 0x4177a9.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                       ; 0x4115ba-0x4115bd
i32 player = argument 1     # player number, slot 0 to 6     ; 0x4115be
i32[0x470c30 + player * 4] research_building_cap = 2         ; 0x4115c1
u32[0x4b5218 + player * 4] research_list = 0x47071c     # Senator Bob's research list (20 technologies) ; 0x4115cc
i32[0x4b5234 + player * 4] defense_level = 0                 ; 0x4115d7-0x4115d9
i32[0x4b5250 + player * 4] aggression = 40                   ; 0x4115e0
ComputerPlayerMinisterSlotsSet 0x412de5(player, 0x4707b4, 0)     # Senator Bob's own minister weight list; slots not cleared first ; 0x4115eb-0x4115f3
u32 roll = FirstGeneratorNext 0x440696()                     ; 0x4115f8
if (roll & 1) == 0     # bit 0 of the low byte                ; 0x4115fd-0x4115ff
    ComputerPlayerRaceOpeningScriptChoose 0x417774(player)     # the race's opening script; then jumps to the frame exit ; 0x411601-0x411607
else
    if i8[0x4ed50e + player * 0x25e] >= 0 (signed) and sx8(i8[0x4ed50e + player * 0x25e]) < 7 (signed)     # race (player record + 2) is 0 to 6; player * 0x12f * 2, signed product, lower 32 bits kept ; 0x411609-0x41162a
        i32[0x4b56fc + player * 4] opening_script_running = 1     ; 0x41162c
        u32[0x4b56c4 + player * 4] opening_script_position = 0x470814     # Senator Bob's own opening script; the script index 0x4b56e0 is not set; then jumps to the frame exit ; 0x411637-0x411642
    else
        i32[0x4b56fc + player * 4] opening_script_running = 0     # no opening script ; 0x411644-0x411646
    end
end
frame pop ebx; pop ebp; ret 4                                ; 0x41164d-0x41164f
```
