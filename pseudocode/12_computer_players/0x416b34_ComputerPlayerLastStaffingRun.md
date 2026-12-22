# 0x416b34 ComputerPlayerLastStaffingRun
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x416b34 |
| Name | ComputerPlayerLastStaffingRun |
| Range | 0x416b34-0x416bb5 129 sha256:3657f811b48b28eacc1b3f5a1b2d649308798537c5e5dfb607824b0efb2838ca |
| System | 12 |
| File | 12_computer_players/0x416b34_ComputerPlayerLastStaffingRun.md |
| Status | written |
| Build order | 26 |
| Tracker | 552 |
| Rules | F33.16 |
| Arguments | stdcall ret 4; player:i32@[ebp+8] (player number 0 to 6) |
| Returns | none |
| Reads | 0x4ed54e:address player records + 0x42 (0x25e-byte records from 0x4ed50c; the six minister slots at + 0x5a + 0x56 x minister are passed by address); 0x4b4d60:address colony's territory list ring, first entry (passed to the callees); 0x4f241e:address territory records, 0x6ce bytes each (the loop end); 0x4f2aec:address territory record 1 (the loop start); 0x47fb68:i16 territory count; territory + 0x20 (i8 owner) |
| Writes | none |
| Random | none |
| Calls | 0x416fcd LaborMinisterFreeWorkersShareOut; 0x4170ea ComputerPlayerMinisterWorkersPlace; 0x445a88 SendPutIdleColonistsToWork |
| Called by | 0x411652 SenatorBobTurn; 0x411957 WilliamTheCoolTurn; 0x411b81 PsychoPsusieTurn; 0x411d33 SpyderTheSpoilerTurn; 0x411f14 TechademusTurn |
| Data | none |
| Tests |  |

## What it does

The last staffing of a computer player's turn: Labor's worker sharing again (0x416fcd), then each of the six ministers in slot order staffs its buildings for every bar kind with no credits for moving colonists (0x4170ea, mask -1), then every territory 1 to the territory count that the player owns gets command 31 for all its idle colonists with no building chosen (0x445a88(territory, -1, 0, 1, 1)).

## How it is used

No random draws, its callees 0x416fcd, 0x4170ea and 0x445a88 included.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi ; 0x416b34-0x416b39
i32 player = argument 1     # player number 0 to 6       ; 0x416b3a
ptr record_plus_0x42 = 0x4ed54e + player * 0x25e     # player records + 0x42 (signed product, lower 32 bits kept) ; 0x416b3d-0x416b43
LaborMinisterFreeWorkersShareOut 0x416fcd(player, 0x4b4d60)     # colony territory list ring ; 0x416b49-0x416b4f
i32 minister = 0                                             ; 0x416b54
while minister < 6 (signed)     # tested at the end of each pass; the first pass always runs ; 0x416b6f-0x416b72
{
    ptr slot = record_plus_0x42 + minister * 0x56 + 0x18     # the minister's slot record, player record + 0x5a + 0x56 x minister ; 0x416b56-0x416b5b
    ComputerPlayerMinisterWorkersPlace 0x4170ea(player, slot, 0x4b4d60, -1, 0)     # every bar kind, no credits for moving colonists ; 0x416b5e-0x416b69
    minister = minister + 1                                  ; 0x416b6e
}
ptr territory = 0x4f2aec     # territory record 1 (territory records 0x4f241e, 0x6ce bytes each) ; 0x416b74-0x416b79
while territory <= 0x4f241e + sx16(i16[0x47fb68]) * 0x6ce (unsigned)     # through the last territory, number territory count; tested before each pass ; 0x416b97-0x416bac
{
    if sx8(i8[territory + 0x20]) == player     # owner ; 0x416b7b-0x416b81
    {
        SendPutIdleColonistsToWork 0x445a88(territory, -1, 0, 1, 1)     # command 31: all idle colonists, no building chosen, passes 2 and 3 ; 0x416b83-0x416b8c
    }
    territory = territory + 0x6ce     # next territory record ; 0x416b91
}
frame pop edi; pop esi; pop ebx; pop ebp; ret 4              ; 0x416bae-0x416bb2
```
