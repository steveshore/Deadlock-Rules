# 0x417f4b DefenseMinisterScore
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x417f4b |
| Name | DefenseMinisterScore |
| Range | 0x417f4b-0x417fd8 141 sha256:727ebe21ef91a680e8dfecc0fa1719572a48e514e9c638fa72f92f0d6bdf58b8 |
| System | 12 |
| File | 12_computer_players/0x417f4b_DefenseMinisterScore.md |
| Status | written |
| Build order | 25 |
| Tracker | 573 |
| Rules | F33.9 + F33.6 |
| Arguments | stdcall ret 8; player:i32@[ebp+8] (player number); slot:ptr@[ebp+0xc] (the Defense minister's slot record, player record + 0x5a) |
| Returns | none (eax holds what the last call or read left; the phase runner 0x412eef does not read it) |
| Reads | 0x4b4d60:the colony's territory list ring, first entry (the address is passed as a number); 0x4b5754:u32 Defense minister's wanted building type (low 16 bits read); slot + 0x0 (i8 minister number), + 0x3c (i16 upkeep request) |
| Writes | slot + 0x26 to + 0x3d (12 u16 requested amounts, 11 resources and the upkeep request, cleared by memset); slot + 0x3c (u16 upkeep request); slot + 0x40 (u16 upkeep request start value); slot + 0x44 (u16 wanted building type, 0 when no territory needs a defense); 0x4b51f0:u16 unplaced-workers mark by minister slot 0 to 5 (this minister's set to 0); through callees: 0x4b5754 (0x417efa), the request amounts (0x4125bb), demolitions (0x417c5c) |
| Random | none |
| Calls | 0x45f34c; 0x412653 ComputerPlayerMinisterBuildingUpkeepSum; 0x417efa DefenseMinisterWantedBuildingType; 0x417c5c DefenseMinisterTerritoryChoose; 0x4125bb ComputerPlayerMinisterRequestBuildingCostAdd; 0x4126fe ComputerPlayerMinisterBuildingUpkeepRiseLargest |
| Called by | ptr@0x470b8c |
| Data | none |
| Tests |  |

## What it does

The Defense minister's score step: clears its request, starts the upkeep request and its start value at the upkeep of its buildings (0x412653), clears its unplaced-workers mark, sets the wanted defense type (0x417efa) and, when a territory needs a defense (0x417c5c), keeps that type at slot + 0x44 and adds its price and upkeep to the request (0x4125bb), else keeps 0 there; when the upkeep request is still at its start it adds the largest upkeep rise of its buildings (0x4126fe), 16-bit, wraps.

## How it is used

Entry 0 of the minister table (pointer at 0x470b8c), called by the phase runner 0x412eef in the score phase, first of the six ministers.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi ; 0x417f4b-0x417f50
ptr slot = argument 2     # the Defense minister's slot record ; 0x417f51
i32 player = argument 1     # player number ; 0x417f54
call 0x45f34c(slot + 0x26, 0, 0x18)     # C runtime memset (cdecl): clears the 12 requested amounts, + 0x26 to + 0x3d (11 resources and the upkeep request + 0x3c) ; 0x417f57-0x417f64
i32 upkeep_sum = ComputerPlayerMinisterBuildingUpkeepSum 0x412653(player, slot, 0x4b4d60)     # 0x4b4d60 the colony's territory list ring, first entry ; 0x417f67-0x417f6e
u16[slot + 0x3c] = trunc16(upkeep_sum)     # upkeep request ; 0x417f73
u16[slot + 0x40] = trunc16(upkeep_sum)     # upkeep request start value ; 0x417f77
i32 upkeep_start = sx16(trunc16(upkeep_sum)) ; 0x417f7b
u16[0x4b51f0 + sx8(i8[slot + 0]) * 2] = 0     # unplaced-workers mark of this minister cleared ; 0x417f7e-0x417f81
DefenseMinisterWantedBuildingType 0x417efa(player)     # sets u32[0x4b5754] ; 0x417f8b-0x417f8c
if DefenseMinisterTerritoryChoose 0x417c5c(player) != 0     # a territory needs a defense; this call can also demolish ; 0x417f91-0x417f99
    u16[slot + 0x44] = u16[0x4b5754]     # wanted building type: the Defense minister's wanted type, low 16 bits ; 0x417f9b-0x417fa1
    ComputerPlayerMinisterRequestBuildingCostAdd 0x4125bb(player, slot, sx16(i16[slot + 0x44]))     # its price into the request, and its upkeep while the request is at its start; then on past the else branch ; 0x417fa5-0x417fb1
else
    u16[slot + 0x44] = 0     # no wanted building ; 0x417fb3
end
if sx16(i16[slot + 0x3c]) == upkeep_start ; 0x417fb9-0x417fbf
    u16[slot + 0x3c] = trunc16(u16[slot + 0x3c] + ComputerPlayerMinisterBuildingUpkeepRiseLargest 0x4126fe(player, slot, 0x4b4d60))     # upkeep request still at its start: the largest upkeep rise is added, 16-bit, wraps ; 0x417fc1-0x417fcd
end
frame pop edi; pop esi; pop ebx; pop ebp; ret 8 ; 0x417fd1-0x417fd5
```
