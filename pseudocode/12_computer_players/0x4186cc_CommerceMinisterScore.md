# 0x4186cc CommerceMinisterScore
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4186cc |
| Name | CommerceMinisterScore |
| Range | 0x4186cc-0x41875c 144 sha256:129db005c26a32688251bd2a934cfe167bdf31c948495110739742c2560323de |
| System | 12 |
| File | 12_computer_players/0x4186cc_CommerceMinisterScore.md |
| Status | written |
| Build order | 4 |
| Tracker | 582 |
| Rules | F33.12 |
| Arguments | stdcall ret 8; player:i32@[ebp+8] (player number); slot:ptr@[ebp+0xc] (the Commerce minister's slot, player record + 0x5a + 0x56 x 3) |
| Returns | none |
| Reads | 0x4ed50c:player records, 0x25e bytes each (the address is used as a number); 0x4b4d60:the colony's territory list ring, first entry (the address is used as a number, passed to the callees); slot + 0x0 (i8 minister position); slot + 0x3c (i16 upkeep request); 0x4b586c:ptr current minister slot; 0x4b5834:u16 Commerce building list entry 0, low 16 bits (the first type on the list) |
| Writes | 0x4b5868:ptr current player record; 0x4b586c:ptr current minister slot (this slot); 0x4b51f0:u16 unplaced-workers mark by minister position (6 values), this minister's set to 0; slot + 0x26 (12 i16 request values, cleared); slot + 0x3c (i16 upkeep request: the upkeep sum, plus the largest rise when still at its start); slot + 0x40 (i16 upkeep request start value); slot + 0x44 (i16 wanted building type) |
| Random | none |
| Calls | 0x45f34c; 0x412653 ComputerPlayerMinisterBuildingUpkeepSum; 0x4181ad CommerceMinisterBuildingListChoose; 0x4126fe ComputerPlayerMinisterBuildingUpkeepRiseLargest |
| Called by | ptr@0x470bbc |
| Data | none |
| Tests |  |

## What it does

The Commerce minister's score step (spec F33.6, F33.12): clears its request and its unplaced-workers mark, sets the upkeep request and its start value to its buildings' upkeep sum (0x412653), runs the choice 0x4181ad (which adds the cost of each building it lists), adds the largest upkeep rise (0x4126fe) when the upkeep request is still at its start, and keeps the first type on the list 0x4b5834 (0 when empty) as its wanted building at slot + 0x44.

## How it is used

Commerce's score pointer in the minister step table 0x470b88 (0x470bbc), called by the phase runner 0x412eef in phase 0 with (player, slot); it also sets the globals 0x4b5868 and 0x4b586c that the orders step 0x41875c sets again.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi ; 0x4186cc-0x4186d1
ptr slot = argument 2     # the Commerce minister's slot, player record + 0x5a + 0x56 x 3 ; 0x4186d2
i32 player = argument 1     # player number ; 0x4186d5
ptr player_record = 0x4ed50c + player * 0x25e     # player records, 0x25e bytes each ; 0x4186d8-0x4186de
u32[0x4b5868] current_player_record = player_record ; 0x4186e4
u32[0x4b586c] current_minister_slot = slot ; 0x4186e9
i32 position = sx8(i8[slot + 0x0])     # the minister's position (3 Commerce) ; 0x4186ef
u16[0x4b51f0 + position * 2] = 0     # unplaced workers last time: cleared ; 0x4186f2
call 0x45f34c(u32[0x4b586c] + 0x26, 0, 0x18)     # memset: the 12 request 16-bit values of the slot to 0 ; 0x4186fc-0x41870e
i16 upkeep_start = trunc16(ComputerPlayerMinisterBuildingUpkeepSum 0x412653(player, slot, 0x4b4d60))     # 0x4b4d60 the colony's territory list ring, first entry ; 0x418711-0x418718
u16[slot + 0x3c] = upkeep_start     # upkeep request ; 0x41871d
u16[slot + 0x40] = upkeep_start     # upkeep request start value ; 0x418721
i32 start = sx16(upkeep_start) ; 0x418725
CommerceMinisterBuildingListChoose 0x4181ad(player, 0x4b4d60)     # the Commerce choice: fills the list 0x4b5834 and adds each building's cost to the request ; 0x418728-0x41872e
if start == sx16(i16[slot + 0x3c])     # the upkeep request is still at its start ; 0x418733-0x418739
{
    u16[slot + 0x3c] = trunc16(i16[slot + 0x3c] + ComputerPlayerMinisterBuildingUpkeepRiseLargest 0x4126fe(player, slot, 0x4b4d60))     # 16-bit, wraps ; 0x41873b-0x418747
}
u16[slot + 0x44] = trunc16(u32[0x4b5834])     # the wanted building type: the first on the Commerce list (0 when the list is empty) ; 0x41874b-0x418751
frame pop edi; pop esi; pop ebx; pop ebp; ret 8 ; 0x418755-0x418759
```
