# 0x419eb9 TechnologyMinisterOrders
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x419eb9 |
| Name | TechnologyMinisterOrders |
| Range | 0x419eb9-0x419f75 188 sha256:5ab4b7a575bbc0f88c81f10eef28591166be18d779e4259eeac100f79a87b4a5 |
| System | 12 |
| File | 12_computer_players/0x419eb9_TechnologyMinisterOrders.md |
| Status | written |
| Build order | 26 |
| Tracker | 613 |
| Rules | F33.1; F33.4 + F33.14 |
| Arguments | stdcall ret 8; player:i32@[ebp+8] (player number 0 to 6); slot:ptr@[ebp+0xc] (the Technology minister's slot, player record + 0x5a + 0x56 x position) |
| Returns | none (eax is left as the last callee or test left it) |
| Reads | 0x4ed50c:player records, 0x25e bytes each, slots 0 to 6 (the address is used as a number); 0x47fb5c:u8 computer flags (bit 0x20 Hog Tied); 0x476a44:u32 Technology's research wish list (technology numbers ended by a 0; the address is passed as a number); 0x4b58e8:ptr the Technology minister's current player record (read back for the placement); 0x4b58e4:u32 Technology's worker bar mask (read back for the or and the staffing); 0x4b5768:i16 all ministers' Electronics requests (Commerce demand array 0x4b5758, 16-bit value 8); 0x4b4d28:i32 the colony's Electronics stock (colony stats 0x4b4ce8 + 0x40); 0x4b4d60:the colony's territory list ring, first entry (the address is passed as a number); slot + 0x44 (i16 wanted research building type, 19, 18, 17 or 0) |
| Writes | 0x4b58e8:ptr the Technology minister's current player record; 0x4b58ec:ptr the Technology minister's current minister slot (this slot); 0x4b58e4:u32 Technology's worker bar mask (0x20024: construction bit 2, research bit 5, upgrade bit 17; or 0x40 electronics bit 6 when short; read by the follow-up 0x419f75); slot + 0x44 (u16 wanted research building type: 0 once placed, lowered by 1 per failed placement, the first wish again when none of 17 and up was placed); through callees: the research wish and choice (0x419ae0, 0x41983b), a new building (0x41372f), bar shares (0x419b33), workers and colonist moves (0x4170ea) |
| Random | none |
| Calls | 0x419ae0 ComputerPlayerResearchWishFromList; 0x41983b TechnologyMinisterResearchChoose; 0x41372f ComputerPlayerMinisterBuildingPlace; 0x419b33 TechnologyMinisterBarSharesSet; 0x4170ea ComputerPlayerMinisterWorkersPlace |
| Called by | ptr@0x470bd0 |
| Data | computer_players.json#tables.minister_wish_lists |
| Tests |  |

## What it does

The Technology minister's orders step (spec F33.14, F33.1), skipped entirely after recording the player record and slot when the Hog Tied flag (computer flag 0x20) is set: it names Technology's research wish, chooses research, places the wanted research building (purpose 6), trying the next lower type on each failure down to 17 and keeping the first wish when none is placed, sets its worker bar mask (electronics added when all ministers' Electronics requests exceed the stock, signed), sets its bars (0x419b33) and places its workers with no credits for moving colonists.

## How it is used

Reached through the minister table 0x470b88 (Technology, + 0x48 entry, orders routine at 0x470bd0), which ComputerPlayerMinisterSlotsSet 0x412de5 copies into the minister's slot (+ 0x6); ComputerPlayerMinistersPhaseRun 0x412eef calls it in phase 1 of the personality's turn (after the budget allocator, before the worker share-out 0x416fcd).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi                        ; 0x419eb9-0x419ebe
ptr slot = argument 2     # the Technology minister's slot in the player record (ebx) ; 0x419ebf
i32 player = argument 1     # player number 0 to 6 (esi)                          ; 0x419ec2
u32[0x4b58e8] = 0x4ed50c + player * 0x25e     # the Technology minister's current player record; signed product, lower 32 bits kept ; 0x419ec5-0x419ed1
u32[0x4b58ec] = slot     # the Technology minister's current minister slot        ; 0x419ed6
if (u8[0x47fb5c] & 0x20) != 0, return     # computer flags: Hog Tied, the orders are skipped entirely ; 0x419edc-0x419ee3
ComputerPlayerResearchWishFromList 0x419ae0(player, 4, 0x476a44)     # minister 4 Technology, Technology's wish list ; 0x419ee9-0x419ef1
TechnologyMinisterResearchChoose 0x41983b(player)                               ; 0x419ef6-0x419ef7
i32 first_wish = sx16(i16[slot + 0x44])     # the wanted research building type set by the score step (19, 18, 17 or 0) ; 0x419efc
while sx16(i16[slot + 0x44]) >= 17 (signed)     # tested first; the jump at 0x419f00 enters here ; 0x419f00, 0x419f22-0x419f27
    if ComputerPlayerMinisterBuildingPlace 0x41372f(u32[0x4b58e8], slot, 0, 6) != 0     # any territory, purpose 6 ; 0x419f02-0x419f14
        u16[slot + 0x44] = 0     # placed: no wish left                           ; 0x419f16
        break     # to the test below; 0 is not 16                               ; 0x419f1c
    u16[slot + 0x44] = trunc16(u16[slot + 0x44] - 1)     # not placed: the next lower research building ; 0x419f1e
if sx16(i16[slot + 0x44]) == 16     # none of 17 and up was placed               ; 0x419f29-0x419f2e
    u16[slot + 0x44] = trunc16(first_wish)     # keep the first wish             ; 0x419f30
u32[0x4b58e4] = 0x20024     # Technology's worker bar mask: construction (bit 2), research (bit 5), upgrade (bit 17) ; 0x419f34
if sx16(i16[0x4b5768]) > i32[0x4b4d28] (signed)     # all ministers' Electronics requests above the colony's Electronics stock ; 0x419f3e-0x419f4b
    u32[0x4b58e4] = u32[0x4b58e4] | 0x40     # add electronics (bit 6)           ; 0x419f4d
TechnologyMinisterBarSharesSet 0x419b33(player)                                 ; 0x419f54-0x419f55
ComputerPlayerMinisterWorkersPlace 0x4170ea(player, slot, 0x4b4d60, u32[0x4b58e4], 0)     # 0x4b4d60 the colony's territory list ring, first entry; no credits for moving colonists ; 0x419f5a-0x419f69
frame pop edi; pop esi; pop ebx; pop ebp; ret 8                                  ; 0x419f6e-0x419f72
```
