# 0x41956e LaborMinisterScore
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41956e |
| Name | LaborMinisterScore |
| Range | 0x41956e-0x419696 296 sha256:7e6d2e3de02236cff7a4d776bc4bc8c058a3b42cc395b72cf35ac39f5e03d89f |
| System | 12 |
| File | 12_computer_players/0x41956e_LaborMinisterScore.md |
| Status | written |
| Build order | 25 |
| Tracker | 600 |
| Rules | F33.13 |
| Arguments | stdcall ret 8; player:i32@[ebp+8] (player number); slot:ptr@[ebp+0xc] (the Labor minister's slot, player record + 0x5a + 0x56 x 5) |
| Returns | none |
| Reads | 0x4ed50c:player records, 0x25e bytes each (the address is used as a number); 0x4ed50e:i8 player records + 2 race (0x25e-byte records from 0x4ed50c); 0x4b8726:u16 race table row 21 riot threshold (working table 0x4b8600 + 14 x 21, 16-bit value per race); 0x4b4d60:the colony's territory list ring, first entry (the address is used as a number, passed to the callees); 0x4b5878:i32 Labor's food need; 0x4b58c8:u32 Labor's short-of-food mark by player (7 32-bit values, set by the follow-up 0x41970e); 0x4b58c4:u32 count of Labor's wanted-building list; slot + 0x0 (i8 minister position); slot + 0x3c (i16 upkeep request) |
| Writes | 0x4b5870:ptr Labor's current player record; 0x4b5874:ptr Labor's current minister slot (this slot); 0x4b58c4:u32 count of Labor's wanted-building list (cleared, then one more for a Farm); 0x4b51f0:u16 unplaced-workers mark by minister position (6 values), this minister's set to 0; 0x4b5878:i32 Labor's food need (the colony's colonists / 100 summed per territory; 0 for a race whose riot threshold is 0); 0x4b587c:u8 Labor's wanted-building list, building type of an entry (6-byte entries, + 0); 0x4b587e:u32 Labor's wanted-building list, territory of an entry (+ 2; 0 = anywhere); slot + 0x26 (12 i16 request values, cleared); slot + 0x3c (i16 upkeep request: the upkeep sum, plus the largest rise when still at its start); slot + 0x40 (i16 upkeep request start value) |
| Random | none |
| Calls | 0x445e95 SendColonyTaxLevel; 0x45f34c; 0x412653 ComputerPlayerMinisterBuildingUpkeepSum; 0x418a68 LaborMinisterFoodNeedOfColony; 0x418a96 LaborMinisterFoodOutputOfFarms; 0x4125bb ComputerPlayerMinisterRequestBuildingCostAdd; 0x418b83 LaborMinisterMuseumWantedAndTerritoryTaxSet; 0x418d21 LaborMinisterHousingWanted; 0x4126fe ComputerPlayerMinisterBuildingUpkeepRiseLargest |
| Called by | ptr@0x470bdc |
| Data | races.csv |
| Tests |  |

## What it does

The Labor minister's score step (spec F33.13 .308724): sets the colony-wide tax level to light (SendColonyTaxLevel 0x445e95, level 2), clears its requests, its wanted list and its unplaced-workers mark, sets the upkeep request and its start value to its buildings' upkeep sum, works out the food need (0 for a race whose riot threshold is 0), and wants a Farm anywhere (adding its cost) when the colony is marked short of food or its farms' potential food output is below the need. Then it runs the Museum and territory-tax step 0x418b83, the Housing step 0x418d21 when nothing is wanted yet, and adds the largest upkeep rise (0x4126fe) when the upkeep request is still at its start.

## How it is used

Labor's score pointer in the minister step table 0x470b88 (0x470bdc), called by ComputerPlayerMinistersPhaseRun 0x412eef with (player, slot); the globals 0x4b5870, 0x4b5874 and the food need 0x4b5878 it sets are set again by the orders 0x419696 and follow-up 0x41970e, and read by 0x418e72 and 0x418f43.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi ; 0x41956e-0x419573
ptr slot = argument 2     # the Labor minister's slot, player record + 0x5a + 0x56 x 5 ; 0x419574
i32 player = argument 1     # player number ; 0x419577
u32[0x4b5870] labor_player_record = 0x4ed50c + player * 0x25e     # player records, 0x25e bytes each ; 0x41957a-0x419586
u32[0x4b5874] labor_minister_slot = slot ; 0x41958b
u32[0x4b58c4] labor_wanted_count = 0     # count of Labor's wanted-building list ; 0x419591-0x419593
u16[0x4b51f0 + sx8(i8[slot + 0x0]) * 2] = 0     # unplaced-workers mark of the minister's position, cleared ; 0x419598-0x41959b
SendColonyTaxLevel 0x445e95(player, 2)     # colony-wide tax level light (command 33), every turn ; 0x4195a5-0x4195a8
call 0x45f34c(slot + 0x26, 0, 0x18)     # memset: the 12 request 16-bit values of the slot to 0 ; 0x4195ad-0x4195ba
i16 upkeep_start = trunc16(ComputerPlayerMinisterBuildingUpkeepSum 0x412653(player, slot, 0x4b4d60))     # 0x4b4d60 the colony's territory list ring, first entry ; 0x4195bd-0x4195c4
u16[slot + 0x3c] = upkeep_start     # upkeep request ; 0x4195c9
u16[slot + 0x40] = upkeep_start     # upkeep request start value ; 0x4195cd
i32 start = sx16(upkeep_start) ; 0x4195d1
u32[0x4b5878] food_need = LaborMinisterFoodNeedOfColony 0x418a68(player, 0x4b4d60)     # the colony's colonists / 100, summed per territory ; 0x4195d4-0x4195df
if u16[0x4b8726 + sx8(i8[0x4ed50e + player * 0x25e]) * 2] == 0, u32[0x4b5878] food_need = 0     # race table row 21 riot threshold 0 (Cyth): no food need ; 0x4195e4-0x4195ff
i32 farm_output = LaborMinisterFoodOutputOfFarms 0x418a96(player, slot, 0x4b4d60, 1, 1)     # potential food output of its farms, finished and unfinished ; 0x419604-0x41960f
if u32[0x4b58c8 + player * 4] != 0 or farm_output < i32[0x4b5878] (signed)     # marked short of food by last turn's follow-up, or output below the need ; 0x419614-0x419624
{
    u8[0x4b587c + u32[0x4b58c4] * 6] = 4     # wanted-building list entry: building type Farm ; 0x419626-0x41962e
    u32[0x4b587e + u32[0x4b58c4] * 6] = 0     # territory 0: anywhere ; 0x419636-0x419640
    u32[0x4b58c4] = u32[0x4b58c4] + 1 ; 0x419647
    ComputerPlayerMinisterRequestBuildingCostAdd 0x4125bb(player, slot, 4)     # adds the Farm's cost to the request ; 0x41964d-0x419651
}
LaborMinisterMuseumWantedAndTerritoryTaxSet 0x418b83(player, slot, 0x4b4d60) ; 0x419656-0x41965d
if u32[0x4b58c4] == 0     # nothing wanted yet ; 0x419662-0x419669
{
    LaborMinisterHousingWanted 0x418d21(player, slot, 0x4b4d60) ; 0x41966b-0x419672
}
if start == sx16(i16[slot + 0x3c])     # the upkeep request is still at its start ; 0x419677-0x41967d
{
    u16[slot + 0x3c] = trunc16(i16[slot + 0x3c] + ComputerPlayerMinisterBuildingUpkeepRiseLargest 0x4126fe(player, slot, 0x4b4d60))     # 16-bit, wraps ; 0x41967f-0x41968b
}
frame pop edi; pop esi; pop ebx; pop ebp; ret 8 ; 0x41968f-0x419693
```
