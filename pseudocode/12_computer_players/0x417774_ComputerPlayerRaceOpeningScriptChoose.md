# 0x417774 ComputerPlayerRaceOpeningScriptChoose
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x417774 |
| Name | ComputerPlayerRaceOpeningScriptChoose |
| Range | 0x417774-0x417800 140 sha256:cec695b292607a05784ad5889f178d379d302b8a4ab210662650dc4105acad68 |
| System | 12 |
| File | 12_computer_players/0x417774_ComputerPlayerRaceOpeningScriptChoose.md |
| Status | written |
| Build order | 1 |
| Tracker | 568 |
| Rules | F33.16 + .365891 |
| Arguments | stdcall ret 4; player:i32@[ebp+8] (player number, slot 0 to 6) |
| Returns | none |
| Reads | 0x4ed50e:i8 player records + 2 race (0x25e-byte records from 0x4ed50c); 0x476734:i32 race script choice table, 12 script indexes per race (0x476734 + 48 x race + 4 x column); 0x476704:u32 race script addresses, 12 (address of each script's first entry); 0x4b56e0:i32 opening script index per player, 7 (read back right after it is written) |
| Writes | 0x4b56fc:i32 opening script running flag per player, 7 (1 when a script is chosen, 0 for a race outside 0 to 6); 0x4b56e0:i32 opening script index per player, 7 (0 to 11); 0x4b56c4:u32 opening script position per player, 7 (address of the next script entry, set to the chosen script's first entry) |
| Random | first generator x1 @0x4177a9 |
| Calls | 0x440696 FirstGeneratorNext |
| Called by | 0x4115ba SenatorBobSetup; 0x4117b0 WilliamTheCoolSetup; 0x411c9d PsychoPsusieSetup; 0x411ce8 SpyderTheSpoilerSetup; 0x411ea8 TechademusSetup |
| Data | computer_players.json#tables.race_script_choice; computer_players.json#tables.race_script_addresses |
| Tests | T3-0x417774-01 |

## What it does

Chooses the player's race opening script (spec .365891): for a race 0 to 6 it marks a script as running (0x4b56fc = 1), takes entry (raw random number mod 12) of the race's 12-entry row of table 0x476734 as the script index (0x4b56e0) and sets the script position (0x4b56c4) to that script's address from 0x476704. A race outside 0 to 6 gets no script (0x4b56fc = 0) and no draw.

## How it is used

Called at the end of every personality's setup: always by William the Cool 0x4117b0, Psycho Psusie 0x411c9d, Spyder the Spoiler 0x411ce8 and Techademus 0x411ea8, and by Senator Bob 0x4115ba when his own draw (0x4115f8, raw number & 1) is 0. Draw order: one first-generator draw at 0x4177a9 after the flag is set (Bob's draw at 0x4115f8 comes before the call).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                       ; 0x417774-0x417777
i32 player_number = argument 1                               ; 0x417778
if i8[0x4ed50e + player_number * 0x25e] >= 0 (signed) and sx8(i8[0x4ed50e + player_number * 0x25e]) < 7 (signed)     # race (player record + 2) is 0 to 6 ; 0x41777b-0x41779c
    i32[0x4b56fc + player_number * 4] = 1     # opening script running ; 0x41779e
    u32 roll = FirstGeneratorNext 0x440696()                 ; 0x4177a9
    u32 column = roll mod 12     # unsigned remainder; the quotient is not used ; 0x4177ae-0x4177b5
    i32 race = sx8(i8[0x4ed50e + player_number * 0x25e])    ; 0x4177b7-0x4177bd
    i32[0x4b56e0 + player_number * 4] = i32[0x476734 + race * 48 + column * 4]     # script index from the race's 12-entry row ; 0x4177c5-0x4177d4
    u32[0x4b56c4 + player_number * 4] = u32[0x476704 + i32[0x4b56e0 + player_number * 4] * 4]     # address of the script's first entry; then jumps to the frame exit ; 0x4177db-0x4177f0
else
    i32[0x4b56fc + player_number * 4] = 0     # no opening script ; 0x4177f2-0x4177f4
end
frame pop ebx; pop ebp; ret 4                                ; 0x4177fb-0x4177fd
```
