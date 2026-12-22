# 0x416039 ComputerPlayerBuildUpBuildingStart
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x416039 |
| Name | ComputerPlayerBuildUpBuildingStart |
| Range | 0x416039-0x41609e 101 sha256:6a49c98736fc8734d20c4b395e86435772984fe56c62bb6650c1c96e70b3769a |
| System | 12 |
| File | 12_computer_players/0x416039_ComputerPlayerBuildUpBuildingStart.md |
| Status | written |
| Build order | 26 |
| Tracker | 542 |
| Rules | F33.16 |
| Arguments | stdcall ret 0x10; player:i32@[ebp+8] (the computer player, passed on to 0x415fa4, which does not read it); type:i32@[ebp+0xc] (building type, from the script step + 1); cost:ptr@[ebp+0x10] (cost record of the type from PriceOfBuildingType 0x4295cd: + 4 + 4 x r amount of resource r, r 0 to 10); minister:u8@[ebp+0x14] (owning minister 0 to 5, from the script step + 2) |
| Returns | u32@eax 1 when a building was started; 0 when no site was found or the start failed |
| Reads | 0x4b4d60:colony's territory list ring, first entry (the address is passed as a number) |
| Writes | building + 0xe (u8 owning minister) of the new building |
| Random | none |
| Calls | 0x4176bd ComputerPlayerBuildingSiteChoose; 0x4457ff SendBuildingStart; 0x415fa4 ComputerPlayerBudgetPoolReduceByCost; 0x413a98 ComputerPlayerConstructionSiteWorkersAdd |
| Called by | 0x41634e ComputerPlayerBuildUpBuildingsStart |
| Data | none |
| Tests |  |

## What it does

Starts one building of a type for a build-up script step (spec F33.16 .355010, .366860): picks the site with ComputerPlayerBuildingSiteChoose 0x4176bd (purpose 0, the colony's territory list, any continent) and starts it there (SendBuildingStart 0x4457ff); when a building was made it takes the cost out of the budget pool (0x415fa4), gives the building to the step's minister (+0xe) and puts workers on it (0x413a98), and returns 1; otherwise it returns 0.

## How it is used

Called by the build-up script's building step 0x41634e once per missing building; on a 0 the caller sets the cost aside in the pool (0x415de6).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8; push ebx; push esi; push edi ; 0x416039-0x416041
i32 type = i32[ebp + 0xc]     # building type                       ; 0x416042
u32 started = 0                                                      ; 0x416045
ptr territory = ComputerPlayerBuildingSiteChoose 0x4176bd(type, 0, 0x4b4d60, address of u32 square, -1)     # square: local [ebp - 8], the chosen square     # purpose 0; 0x4b4d60 colony's territory list ring, first entry; any continent ; 0x416047-0x416055
if territory != 0                                                    ; 0x41605a-0x41605e
    ptr building = SendBuildingStart 0x4457ff(territory, type, square)     # local [ebp - 4] ; 0x416060-0x41606a
    if building != 0                                                 ; 0x41606d-0x41606f
        started = 1                                                  ; 0x416071
        ComputerPlayerBudgetPoolReduceByCost 0x415fa4(i32[ebp + 8] player, ptr[ebp + 0x10] cost)     # take the price out of the budget pool ; 0x416076-0x41607c
        u8[building + 0xe] owning_minister = u8[ebp + 0x14] minister     ; 0x416081-0x416087
        ComputerPlayerConstructionSiteWorkersAdd 0x413a98(territory, building)     # workers added, not used ; 0x41608a-0x41608e
    end
end
return started                                                       ; 0x416093
frame pop edi; pop esi; pop ebx; pop ecx; pop ecx; pop ebp; ret 0x10 ; 0x416095-0x41609b
```
