# 0x41893e GovernmentMinisterScore
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41893e |
| Name | GovernmentMinisterScore |
| Range | 0x41893e-0x418a06 200 sha256:d24aba17a7867c3c9756a4f952758e3165f2108bcea2a7533b6d7a7bcf32adb1 |
| System | 12 |
| File | 12_computer_players/0x41893e_GovernmentMinisterScore.md |
| Status | written |
| Build order | 3 |
| Tracker | 588 |
| Rules | F33.11 |
| Arguments | stdcall ret 8; player:i32@[ebp+8] (player number); slot:ptr@[ebp+0xc] (the Government minister's slot, player record + 0x5a + 0x56 x 2) |
| Returns | none |
| Reads | 0x4ed500:i32 turn number; 0x4ed50c:player records, 0x25e bytes each (the address is used as a number, passed to PriceOfBuildingType); 0x4ed518:i32 player record + 0xc credits; 0x4b4d60:the colony's territory list ring, first entry (the address is used as a number, passed to 0x412653); slot + 0x0 (i8 minister position); slot + 0x42 (i16 labor, workers given); slot + 0x44 (i16 wanted building type); [ebp - 0x20] (u32 counts + 0x79c: the whole-colony count of family 7, Shipyard or Hydroport, owned by minister 4); [ebp - 0x7ec] (i32 price + 0x4: the Shipyard's money cost) |
| Writes | 0x4b51f0:u16 unplaced-workers mark by minister position (6 values), this minister's set to 0; slot + 0x26 (12 i16 request values, cleared); slot + 0x3c (i16 upkeep request: the upkeep sum); slot + 0x44 (i16 wanted building type: 23 Shipyard or 33 City Center); [ebp - 0x7bc] (0x7bc-byte family counts, filled by 0x4138e1); [ebp - 0x7f0] (13 i32 price, filled by 0x4295cd) |
| Random | none |
| Calls | 0x4138e1 ComputerPlayerMinisterBuildingCountsByContinentAndFamily; 0x45f34c; 0x412653 ComputerPlayerMinisterBuildingUpkeepSum; 0x4295cd PriceOfBuildingType; 0x4188f5 GovernmentMinisterCoastalTerritoryWithoutShipyardFind; 0x4125bb ComputerPlayerMinisterRequestBuildingCostAdd |
| Called by | ptr@0x470bac |
| Data | none |
| Tests |  |

## What it does

The Government minister's score step (spec F33.11): counts minister 4's buildings by family (0x4138e1), clears its request and unplaced-workers mark, sets the upkeep request to its buildings' upkeep sum (0x412653), and wants a Shipyard (23) when the turn is above 20, a coastal territory with colonists has no shipyard (0x4188f5), its labor (+ 0x42) is at least 8 x the shipyard count, that count is under 2 and the player's credits are below the Shipyard's money cost; else a City Center (33). The wanted type's cost is then added to its request (0x4125bb).

## How it is used

Government's score pointer in the minister step table 0x470b88 (0x470bac), called by the phase runner 0x412eef in phase 0 with (player, slot).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x7f0; push ebx; push esi ; 0x41893e-0x418948
ptr slot = argument 2     # the Government minister's slot, player record + 0x5a + 0x56 x 2 ; 0x418949
i32 player = argument 1     # player number ; 0x41894c
# counts = [ebp - 0x7bc], 0x7bc bytes: 33 rows of 15 u32 counts by family (row 32 the whole colony)
ComputerPlayerMinisterBuildingCountsByContinentAndFamily 0x4138e1(player, 4, address of counts)     # minister 4 (Technology), not 2 ; 0x41894f-0x418959
call 0x45f34c(slot + 0x26, 0, 0x18)     # memset: the 12 request 16-bit values of the slot to 0 ; 0x41895e-0x41896b
u16[slot + 0x3c] = trunc16(ComputerPlayerMinisterBuildingUpkeepSum 0x412653(player, slot, 0x4b4d60))     # upkeep request; 0x4b4d60 the colony's territory list ring, first entry ; 0x41896e-0x41897a
i32 position = sx8(i8[slot + 0x0])     # the minister's position (2 Government) ; 0x41897e
u16[0x4b51f0 + position * 2] = 0     # unplaced workers last time: cleared ; 0x418981
# price = [ebp - 0x7f0], 13 32-bit numbers: + 0 labor, + 4 + 4k amount of resource k, + 0x30 technology
PriceOfBuildingType 0x4295cd(0x4ed50c + player * 0x25e, 23, 1, address of price)     # Shipyard; player record ; 0x41898b-0x4189a3
# shipyards = i32[ebp - 0x20] = counts + 0x780 + 4 x 7: the whole-colony count of family 7 (Shipyard or Hydroport) owned by minister 4
if i32[0x4ed500] turn_number > 20 (signed) ; 0x4189a8-0x4189af
    and GovernmentMinisterCoastalTerritoryWithoutShipyardFind 0x4188f5(player) != 0 ; 0x4189b1-0x4189b9
    and sx16(i16[slot + 0x42]) >= shipyards << 3 (signed)     # labor (workers given) at least 8 x the count ; 0x4189bb-0x4189c7
    and shipyards < 2 (signed) ; 0x4189c9-0x4189cd
    and i32[0x4ed518 + player * 0x25e] < i32[price + 0x4] (signed)     # 0x4ed518 player record + 0xc credits, below the Shipyard's money cost ; 0x4189cf-0x4189e2
{
    u16[slot + 0x44] = 23     # wanted building: Shipyard ; 0x4189e4-0x4189ea
}
else
{
    u16[slot + 0x44] = 33     # wanted building: City Center ; 0x4189ec
}
ComputerPlayerMinisterRequestBuildingCostAdd 0x4125bb(player, slot, sx16(i16[slot + 0x44]))     # adds its cost; its upkeep only while + 0x3c equals + 0x40, which this routine never sets ; 0x4189f2-0x4189f9
frame pop esi; pop ebx; mov esp, ebp; pop ebp; ret 8 ; 0x4189fe-0x418a03
```
