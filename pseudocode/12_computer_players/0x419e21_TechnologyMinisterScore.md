# 0x419e21 TechnologyMinisterScore
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x419e21 |
| Name | TechnologyMinisterScore |
| Range | 0x419e21-0x419eb9 152 sha256:ddfda4611b9a0fd06de40718ed0c74db748345257851b5b70d07b7fc571c4af5 |
| System | 12 |
| File | 12_computer_players/0x419e21_TechnologyMinisterScore.md |
| Status | written |
| Build order | 25 |
| Tracker | 612 |
| Rules | F33.14 + F33.6 |
| Arguments | stdcall ret 8; player:i32@[ebp+8] (player number); slot:ptr@[ebp+0xc] (the Technology minister's slot, player record + 0x5a + 0x56 x 4) |
| Returns | none |
| Reads | 0x4ed50c:player records, 0x25e bytes each (the address is used as a number); 0x4b4d60:the colony's territory list ring, first entry (the address is used as a number, passed to 0x412653 and 0x4126fe); slot + 0x0 (i8 minister position); slot + 0x3c (i16 upkeep request); slot + 0x44 (i16 wanted building type) |
| Writes | 0x4b58e8:ptr the Technology minister's current player record; 0x4b58ec:ptr the Technology minister's current minister slot; 0x4b51f0:u16 unplaced-workers mark by minister position (6 values), this minister's set to 0; slot + 0x26 (12 i16 request values, cleared); slot + 0x3c (i16 upkeep request: the upkeep sum, plus the largest rise when still at its start); slot + 0x40 (i16 upkeep request start value); slot + 0x44 (i16 wanted building type: 19, 18, 17 or 0) |
| Random | none |
| Calls | 0x419d08 TechnologyMinisterBuildingsSwitchOn; 0x45f34c; 0x412653 ComputerPlayerMinisterBuildingUpkeepSum; 0x4199cb TechnologyMinisterResearchBuildingWanted; 0x4125bb ComputerPlayerMinisterRequestBuildingCostAdd; 0x4126fe ComputerPlayerMinisterBuildingUpkeepRiseLargest |
| Called by | ptr@0x470bcc |
| Data | none |
| Tests |  |

## What it does

The Technology minister's score step (spec F33.14 .311723, F33.6): switches on every building it owns (0x419d08, command 26), clears its request and unplaced-workers mark, sets the upkeep request and its start value to its buildings' upkeep sum (0x412653), keeps the research building it wants (0x4199cb, F33.2) at slot + 0x44 and adds its cost (0x4125bb), then adds the largest upkeep rise (0x4126fe) when the upkeep request is still at its start.

## How it is used

Technology's score pointer in the minister step table 0x470b88 (0x470bcc), called by the phase runner 0x412eef in phase 0 with (player, slot); it also sets the globals 0x4b58e8 and 0x4b58ec that the orders step 0x419eb9 and the follow-up 0x419f75 set again.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi    ; 0x419e21-0x419e26
ptr slot = argument 2     # the Technology minister's slot, player record + 0x5a + 0x56 x 4 ; 0x419e27
i32 player = argument 1     # player number ; 0x419e2a
u32[0x4b58e8] = 0x4ed50c + player * 0x25e     # the Technology minister's current player record (player records, 0x25e bytes each); product signed, lower 32 bits kept ; 0x419e2d-0x419e39
u32[0x4b58ec] = slot     # the Technology minister's current minister slot ; 0x419e3e
u16[0x4b51f0 + sx8(i8[slot + 0x0]) * 2] = 0     # unplaced-workers mark of the minister's position (4 Technology) cleared ; 0x419e44-0x419e47
TechnologyMinisterBuildingsSwitchOn 0x419d08(player)     # every building it owns switched on (command 26) ; 0x419e51-0x419e52
call 0x45f34c(slot + 0x26, 0, 0x18)     # C runtime memset, cdecl: the 12 request 16-bit values of the slot to 0 ; 0x419e57-0x419e64
i32 upkeep = ComputerPlayerMinisterBuildingUpkeepSum 0x412653(player, slot, 0x4b4d60)     # 0x4b4d60 the colony's territory list ring, first entry ; 0x419e67-0x419e6e
u16[slot + 0x3c] = trunc16(upkeep)     # upkeep request      ; 0x419e73
u16[slot + 0x40] = trunc16(upkeep)     # upkeep request start value ; 0x419e77
i32 upkeep_start = sx16(trunc16(upkeep))                     ; 0x419e7b
i32 wish = TechnologyMinisterResearchBuildingWanted 0x4199cb(player, slot)     # 19 Collective Tech Lab, 18 Tech Lab, 17 University, or 0 ; 0x419e7e-0x419e80
u16[slot + 0x44] = trunc16(wish)     # wanted building type  ; 0x419e85
if trunc16(wish) != 0                                        ; 0x419e89-0x419e8c
{
    ComputerPlayerMinisterRequestBuildingCostAdd 0x4125bb(player, slot, sx16(i16[slot + 0x44]))     # its cost added, and its upkeep while + 0x3c equals + 0x40 ; 0x419e8e-0x419e95
}
if upkeep_start == sx16(i16[slot + 0x3c])     # the upkeep request is still at its start ; 0x419e9a-0x419ea0
{
    u16[slot + 0x3c] = trunc16(u16[slot + 0x3c] + ComputerPlayerMinisterBuildingUpkeepRiseLargest 0x4126fe(player, slot, 0x4b4d60))     # 16-bit, wraps ; 0x419ea2-0x419eae
}
frame pop edi; pop esi; pop ebx; pop ebp; ret 8               ; 0x419eb2-0x419eb6
```
