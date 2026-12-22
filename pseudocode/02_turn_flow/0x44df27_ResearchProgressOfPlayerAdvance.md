# 0x44df27 ResearchProgressOfPlayerAdvance
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44df27 |
| Name | ResearchProgressOfPlayerAdvance |
| Range | 0x44df27-0x44dfc4 157 sha256:e936a8df3f860ac466dae20d766caf1f2b3be80bfdec66269b4bebfe25e6390f |
| System | 2 |
| File | 02_turn_flow/0x44df27_ResearchProgressOfPlayerAdvance.md |
| Status | written |
| Build order | 8 |
| Tracker | 1718;235 |
| Rules | F23.5; Formulas 31 |
| Arguments | stdcall ret 8; player:ptr@[ebp+8] (player record); points:i32@[ebp+0xc] (the colony's research points this turn, player + 0x3c sign-extended by the caller; only the low 16 bits are added) |
| Returns | none (eax is left from the last call) |
| Reads | player + 0 (i8 player number), + 0x3a (i8 technology being researched, 0 for none); 0x498be4:technology table, 40-byte records 0 to 35 (the address is used as a number): technology + 6 + 2 x player number (i16 research progress), + 0x14 (u32 name text pointer), + 0x1e (i16 cost, read through 0x44dd41) |
| Writes | technology + 6 + 2 x player number (u16 research progress of the technology being researched, raised by the points, 16-bit, wraps) |
| Random | none |
| Calls | 0x44dd41 TechnologyResearchCost; 0x437118 EventMessagePostWithLogValues; 0x44ddb9 ResearchAutomaticPick; 0x44de3b TechnologyLearn |
| Called by | 0x4404a9 EconomyStepOfTurn |
| Data | technologies.csv |
| Tests |  |

## What it does

Research step L-14 for one player (F23.5 .209921, Formulas 31): adds the points to the player's 16-bit progress on the technology being researched (technology 0 when none) and, unless the points are 0 with nothing researched, compares the cost with the progress read back as a signed 16-bit number. When the cost is reached it posts message 46 (name text and technology number) for a real technology, or for technology 0 message 47 when ResearchAutomaticPick 0x44ddb9 finds an open technology, and then learns the technology through TechnologyLearn 0x44de3b, technology 0 included.

## How it is used

Called by the end-of-turn routine 0x4404a9 at 0x440608 for each player slot from 0 up to, but not including, the player count (0x47fb48), with the player record and the sign-extended research points 16-bit value player + 0x3c; no random draws, here or in its callees.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx, esi, edi                 ; 0x44df27-0x44df2c
u32 points = argument 2     # research points of the colony this turn (player + 0x3c, sign-extended by the caller) ; 0x44df2d
ptr player = argument 1     # player record                      ; 0x44df30
i32 researched = sx8(i8[player + 0x3a])     # technology being researched, 0 for none ; 0x44df33
ptr technology = 0x498be4 + researched * 40     # technology record: (researched << 3) + 4 x (researched << 3) ; 0x44df37-0x44df3f
i32 number = sx8(i8[player + 0])     # player number             ; 0x44df45
u16[technology + 6 + number * 2] = trunc16(u16[technology + 6 + number * 2] + trunc16(points))     # this player's research progress; 16-bit add, wraps ; 0x44df48
if points == 0 and u8[player + 0x3a] == 0, return     # no points and nothing being researched: jumps to the frame exit ; 0x44df4d-0x44df55
i32 cost = TechnologyResearchCost 0x44dd41(player, technology)     # the technology's cost, sx16(i16[technology + 0x1e]) ; 0x44df57-0x44df59
i32 progress = sx16(i16[technology + 6 + sx8(i8[player + 0]) * 2])     # progress read back, signed 16-bit ; 0x44df5e-0x44df61
if cost > progress (signed), return     # cost not reached: jumps to the frame exit ; 0x44df66-0x44df68
if u8[player + 0x3a] != 0     # a technology is being researched ; 0x44df6a-0x44df6e
    EventMessagePostWithLogValues 0x437118(sx8(i8[player + 0]), 46, u32[technology + 0x14], 0, 0, 0, sx8(i8[player + 0x3a]), 0)     # message 46 "%s technology has just been developed!" with the name text and the technology number; then jumps past the else ; 0x44df70-0x44df8b
else
    i32 open = ResearchAutomaticPick 0x44ddb9(player, 0)     # used only as a test: is any technology open to the player ; 0x44df8d-0x44df90
    if open != 0                                                 ; 0x44df95-0x44df97
        EventMessagePostWithLogValues 0x437118(sx8(i8[player + 0]), 47, 0, 0, 0, 0, sx8(i8[player + 0x3a]), 0)     # message 47 "research center on-line"; the technology number is 0 here ; 0x44df99-0x44dfae
    end
end
TechnologyLearn 0x44de3b(sx8(i8[player + 0]), technology)     # also runs for technology 0 ; 0x44dfb3-0x44dfb8
frame pop edi, esi, ebx; pop ebp; ret 8                          ; 0x44dfbd-0x44dfc1
```
