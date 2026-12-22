# 0x41483c ComputerPlayerBuildUpOneStepScriptChoose
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41483c |
| Name | ComputerPlayerBuildUpOneStepScriptChoose |
| Range | 0x41483c-0x414949 269 sha256:504c8c0558827e4d2818b6e324a7e64032f48729af8b526211eb4801bef92858 |
| System | 12 |
| File | 12_computer_players/0x41483c_ComputerPlayerBuildUpOneStepScriptChoose.md |
| Status | written |
| Build order | 26 |
| Tracker | 513 |
| Rules | F33.16 |
| Arguments | stdcall ret 4; player:i32@[ebp+8] (player number 0 to 6) |
| Returns | ptr@eax the build-up one-step list 0x470cdc with its type and minister bytes set (Farm for Labor, Museum for Labor, or Shipyard for Government), or 0 when none applies and the caller's default script runs |
| Reads | 0x4b4cec:i32 colony stats + 4 colonists; 0x4b4d0c:i32 the colony's stock of resource 1 Food; 0x4ed50e:i8 player records + 2 race (0x25e-byte records from 0x4ed50c); 0x4b8726:u16 race table row 21 riot threshold (working table 0x4b8600 + 14 x 21, 16-bit value per race); 0x4ed518:i32 player records + 0xc credits (also passed by address); 0x4ed656:u16 player records + 0x14a, Government minister slot (+ 0x106) + 0x44 wanted building type; 0x4b4d60:address colony's territory list ring, first entry (passed to the callees) |
| Writes | 0x470cdc:address build-up one-step list (4-byte steps: kind, type, minister, count; only its address is returned); 0x470cdd:u8 one-step list step type (4 Farm, 21 Museum, 23 Shipyard); 0x470cde:u8 one-step list step minister (5 Labor, 2 Government) |
| Random | none |
| Calls | 0x41468f ComputerPlayerFarmsStaffUntilFoodNeedCovered; 0x41476c ComputerPlayerTerritoryNeedingCultureFind; 0x4147e7 GovernmentMinisterUnfinishedShipyardExists |
| Called by | 0x411652 SenatorBobTurn; 0x411d33 SpyderTheSpoilerTurn; 0x411f14 TechademusTurn |
| Data | computer_players.json#tables.build_up_one_step_list; races.csv |
| Tests | T3-0x41483c-01 |

## What it does

Picks the one-step build-up script of a computer player: a Farm for Labor when the food shortfall (colonists / 100 rounded up less the Food stock, at least 0, and 0 for a race with riot threshold 0) is above 0 and staffing the farms (0x41468f with at most 25 credits) cannot cover it; else a Museum for Labor when a territory with morale under 100 has no finished culture building; else a Shipyard for Government when the Government minister wants one or has one under construction. It writes the chosen type and minister into the one-step list 0x470cdc (kind 2 and count 1 stay as the file has them) and returns the list, or returns 0.

## How it is used

Bob 0x411652, Spyder 0x411d33 and Techademus 0x411f14 pass its result to the script runner 0x4163b4, or their default script when it is 0. No random draws, its callees 0x41468f, 0x41476c and 0x4147e7 included.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0xc; push ebx; push esi; push edi ; 0x41483c-0x414844
i32 player = argument 1     # player number 0 to 6       ; 0x414845
ptr script = 0     # no one-step script chosen            ; 0x414848
i32 food_short = (i32[0x4b4cec] + 99) / 100     # colony stats + 4 colonists, divided by 100 rounded up (signed division, rounds toward zero, quotient kept) ; 0x41484a-0x414858
food_short = food_short - i32[0x4b4d0c]     # less the colony's stock of resource 1 Food ; 0x41485a-0x414860
i32 zero = 0                                                 ; 0x414863-0x414865
ptr chosen = address of food_short if zero <= food_short (signed), else address of zero ; 0x414868-0x414875
i32 food_need = i32[chosen]     # the larger of the shortfall and 0 ; 0x414878
i32 race = sx8(i8[0x4ed50e + player * 0x25e])     # player records + 2 race (signed product, lower 32 bits kept) ; 0x41487a-0x414880
if u16[0x4b8726 + race * 2] == 0     # race table row 21 riot threshold 0: a race with no morale ; 0x414888-0x414891
{
    food_need = 0                                            ; 0x414893
}
if food_need != 0                                            ; 0x414895-0x414897
{
    push 0x4b4d60     # argument 5 of the call below (colony territory list ring), pushed early ; 0x414899
    i32 credits_cap = 25                                     ; 0x41489e
    if i32[0x4ed518 + player * 0x25e] > credits_cap (signed)     # player records + 0xc credits ; 0x4148a5-0x4148b5
    {
        chosen = address of credits_cap                      ; 0x4148b7-0x4148ba
    }
    else
    {
        chosen = 0x4ed518 + player * 0x25e     # address of the player's credits ; 0x4148bc-0x4148c2
    }
    u32 covered = ComputerPlayerFarmsStaffUntilFoodNeedCovered 0x41468f(player, 12, food_need, i32[chosen], 0x4b4d60)     # kind 12 food; credits at most 25 ; 0x4148c8-0x4148ce
    if covered == 0                                          ; 0x4148d3-0x4148d5
    {
        script = 0x470cdc     # build-up one-step list    ; 0x4148d7
        u8[0x470cdd] = 4     # step type: Farm           ; 0x4148dc
        u8[0x470cde] = 5     # step minister: Labor      ; 0x4148e3
        go to finish                                         ; 0x4148ea
    }
}
ptr territory = ComputerPlayerTerritoryNeedingCultureFind 0x41476c(player, 0x4b4d60)     # colony territory list ring ; 0x4148ec-0x4148f2
if territory != 0                                            ; 0x4148f7-0x4148f9
{
    script = 0x470cdc                                        ; 0x4148fb
    u8[0x470cdd] = 21     # step type: Museum            ; 0x414900
    u8[0x470cde] = 5     # step minister: Labor          ; 0x414907
    go to finish                                             ; 0x41490e
}
if u16[0x4ed656 + player * 0x25e] != 23     # player records + 0x14a: Government slot + 0x44 wanted building type; 23 Shipyard ; 0x414910-0x41491f
{
    if GovernmentMinisterUnfinishedShipyardExists 0x4147e7(player) == 0, go to finish ; 0x414921-0x414929
}
script = 0x470cdc                                            ; 0x41492b
u8[0x470cdd] = 23     # step type: Shipyard              ; 0x414930
u8[0x470cde] = 2     # step minister: Government         ; 0x414937
finish: return script     # 0x470cdc or 0               ; 0x41493e
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4 ; 0x414940-0x414946
```
