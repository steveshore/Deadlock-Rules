# 0x44dd4f TechnologyResearchTurnsToComplete
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44dd4f |
| Name | TechnologyResearchTurnsToComplete |
| Range | 0x44dd4f-0x44ddb9 106 sha256:e422138dce90ce31e8b93ef5aafbb934a7c815f456a1060d692eb3d0fcd35487 |
| System | 13 |
| File | 13_interface/0x44dd4f_TechnologyResearchTurnsToComplete.md |
| Status | written |
| Build order | 1 |
| Tracker | 1715 |
| Rules | F37.5 |
| Arguments | stdcall ret 8; player:ptr@[ebp+8] (player record); technology:i32@[ebp+0xc] (technology number, 0 to 35) |
| Returns | i32@eax the turns the player needs to finish the technology, 1 or more (the work left divided by the research points per turn, rounded up); -1 when the work left is exactly 0; 0 when the player has no research points |
| Reads | 0x498be4:technology table, 40-byte records (the address is used as a number; the record is passed to TechnologyResearchCost 0x44dd41, which reads + 0x1e research cost); 0x498bea:i16 technology table + 6 research progress, value per player number (indexed by technology x 40 and player number x 2); player+0 (i8 player number); player+0x3c (i16 research points per turn) |
| Writes | none |
| Random | none |
| Calls | 0x44dd41 TechnologyResearchCost |
| Called by | 0x43f4b5 ColonySummaryBuild; 0x4586fe StatisticsDialogListRowDraw; 0x45aae7 ResearchDialogTechnologyDetailsShow |
| Data | technologies.csv |
| Tests | T3-0x44dd4f-01 |

## What it does

Gives the Months To Complete of the Research dialog (F37.5): left = the technology's research cost less the player's progress on it; -1 when left is 0, 0 when the player's research points are 0, 1 when the points are at least left, else left divided by the points (signed, rounding toward zero) plus 1 when the product is below left, which rounds up.

## How it is used

The screens 0x45aae7 (research panel) and 0x4586fe (Statistics list) show a result of 0 or less as Never and 1 as 1 turn; ColonySummaryBuild 0x43f4b5 stores it in the summary at + 0x1c for the current research (player + 0x3a).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi             ; 0x44dd4f-0x44dd53
i32 technology = argument 2                                    ; 0x44dd54
ptr player = argument 1     # player record                    ; 0x44dd57
ptr technology_record = technology * 40 + 0x498be4     # technology table, 40-byte records ; 0x44dd5a-0x44dd62
i32 cost = TechnologyResearchCost 0x44dd41(player, technology_record)     # technology record + 0x1e ; 0x44dd68-0x44dd6a
i32 left = cost - sx16(i16[0x498bea + technology * 40 + sx8(i8[player + 0]) * 2])     # less the player's research progress (technology record + 6, 16-bit value per player number) ; 0x44dd6f-0x44dd82
i32 points = sx16(i16[player + 0x3c])     # research points per turn ; 0x44dd84-0x44dd88
if left == 0                                                   ; 0x44dd8a-0x44dd8c
    return -1     # nothing left to research                   ; 0x44ddb0
end
if points == 0                                                 ; 0x44dd8e-0x44dd90
    return 0     # no research points                          ; 0x44ddac-0x44ddae
end
if points >= left (signed)                                     ; 0x44dd92-0x44dd94
    i32 turns = 1     # also when left is below 0                  ; 0x44dd9d
else
    i32 turns = left / points     # idiv: signed, rounds toward zero, quotient kept ; 0x44dd96-0x44dd9b
end
if left > points * turns (signed)     # imul, lower 32 bits kept ; 0x44dda2-0x44dda7
    turns = turns + 1     # rounds the division up             ; 0x44dda9-0x44ddaa
end
return turns                                                     ; 0x44ddb6
frame pop esi; pop ebx; pop ebp; ret 8     # returns turns in eax ; 0x44ddb3-0x44ddb6
```
