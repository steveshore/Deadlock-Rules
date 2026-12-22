# 0x41ba63 WarMinisterOrders
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41ba63 |
| Name | WarMinisterOrders |
| Range | 0x41ba63-0x41bbb3 336 sha256:87924adede0777af72dc19fae8b7c2a1ca67069c682d465554b3a0a2b8c38fe5 |
| System | 12 |
| File | 12_computer_players/0x41ba63_WarMinisterOrders.md |
| Status | written |
| Build order | 26 |
| Tracker | 630 |
| Rules | F33.10; F33.15 + F33.8 |
| Arguments | stdcall ret 8; player:i32@[ebp+8] (player number 0 to 6); slot:ptr@[ebp+0xc] (the War minister's slot, player record + 0x5a + 0x56 x position; + 0x1 its weight) |
| Returns | none (eax is left as 0x4170ea left it) |
| Reads | 0x4ed50c:player records, 0x25e bytes each, slots 0 to 6 (the address is used as a number); 0x4b6048:War's building counts by continent and family, 0x7bc bytes (the address is passed to 0x4138e1); 0x476aac:u32 War's research wish list (technology numbers ended by a 0; the address is passed as a number); 0x4b5f98:ptr War's current player record (read back for the placement); 0x4b6804:ptr War minister's building site by player (7 x 4 bytes, read again at every use); 0x4b4d60:the colony's territory list ring, first entry (the address is passed as a number); slot + 0x1 (i8 weight), + 0x44 (i16 wanted building type); site territory + 0x20 (i8 owner), + 0x5d4 (u32 across-sea continents mask), + 0x5d8 (i8 land group number) |
| Writes | 0x4b5f98:ptr War's current player record; 0x4b5f9c:ptr War's current minister slot (this slot); 0x4b6804:ptr War minister's building site of the player (0 once the building is placed); slot + 0x44 (u16 wanted building type, 0 once placed); new task force + 0x4 (u32 purpose, 0 housing), + 0x10 (ptr destination, the site); through callees: War's building counts 0x4b6048 (0x4138e1), the research wish (0x419ae0), queued units and unit needs (0x41a430), a new building (0x41372f), a new task force (0x41cec4), bar shares (0x41afa1), workers (0x4170ea) |
| Random | none |
| Calls | 0x4138e1 ComputerPlayerMinisterBuildingCountsByContinentAndFamily; 0x419ae0 ComputerPlayerResearchWishFromList; 0x41a430 WarMinisterUnitsQueueInBuildings; 0x428d9a FinishedBuildingOfFamilyFind; 0x41372f ComputerPlayerMinisterBuildingPlace; 0x41cec4 ComputerTaskForceCreate; 0x41afa1 WarMinisterBarSharesSet; 0x4170ea ComputerPlayerMinisterWorkersPlace |
| Called by | ptr@0x470ba0 |
| Data | computer_players.json#tables.minister_wish_lists |
| Tests |  |

## What it does

The War minister's orders step (spec F33.10, F33.15): it recounts War's buildings, names War's research wish and queues units (0x41a430); then, when there is no site or the site is the player's own territory with a finished housing building, it places the wanted building there (anywhere with no site; purpose 9, or for a Shipyard the lowest continent in the site's across-sea mask, 0 when none) and clears the wish and site on success; otherwise it forms an Expand task force for housing at the site; last it sets its bars and places its workers (bar mask 0x20e04, no credits).

## How it is used

Reached through the minister table 0x470b88 (War, + 0x18 entry, orders routine at 0x470ba0), which ComputerPlayerMinisterSlotsSet 0x412de5 copies into the minister's slot (+ 0x6); ComputerPlayerMinistersPhaseRun 0x412eef calls it in phase 1 of the personality's turn (after the budget allocator, before the worker share-out 0x416fcd).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx; push ebx; push esi; push edi              ; 0x41ba63-0x41ba69
ptr slot = argument 2     # the War minister's slot in the player record (esi)    ; 0x41ba6a
i32 player = argument 1     # player number 0 to 6 (ebx)                          ; 0x41ba6d
u32[0x4b5f98] = 0x4ed50c + player * 0x25e     # War's current player record; signed product, lower 32 bits kept ; 0x41ba70-0x41ba7c
u32[0x4b5f9c] = slot     # War's current minister slot                            ; 0x41ba81
ComputerPlayerMinisterBuildingCountsByContinentAndFamily 0x4138e1(player, 1, 0x4b6048)     # minister 1 War, into War's building counts ; 0x41ba87-0x41ba8f
ComputerPlayerResearchWishFromList 0x419ae0(player, 1, 0x476aac)     # minister 1 War, War's wish list ; 0x41ba94-0x41ba9c
i32 purpose = 9     # the purpose passed to the placement                        ; 0x41baa1
i32 wish = sx16(i16[slot + 0x44])     # War's wanted building type               ; 0x41baa6
# the code subtracts 13, 10, 2 and 8 in turn: 13 Factory, 25 Airport, 33 City Center and every other type go on at 0x41baf7; only 23 Shipyard enters the block
if wish == 23     # Shipyard                                                     ; 0x41baaa-0x41babe
    purpose = 0                                                                  ; 0x41bac0
    if u32[0x4b6804 + player * 4] != 0 and u32[u32[0x4b6804 + player * 4] + 0x5d4] != 0     # War's building site of the player; its across-sea continents mask ; 0x41bac2-0x41bada
        while ((1 << purpose) & u32[u32[0x4b6804 + player * 4] + 0x5d4]) == 0     # tested first; the jump at 0x41badc enters at the test; shift count is the low 5 bits ; 0x41badc, 0x41badf-0x41baf5
            purpose = purpose + 1     # purpose ends as the lowest continent in the mask ; 0x41bade
WarMinisterUnitsQueueInBuildings 0x41a430(player, slot)                         ; 0x41baf7-0x41baf9
# the site u32[0x4b6804 + player * 4] is read again from memory at every use below
if u32[0x4b6804 + player * 4] == 0 or (sx8(i8[u32[0x4b6804 + player * 4] + 0x20]) == player and FinishedBuildingOfFamilyFind 0x428d9a(u32[0x4b6804 + player * 4], 13, 0) != -1)     # no site, or the site is the player's own territory with a finished housing building (family 13) ; 0x41bafe-0x41bb28
    if ComputerPlayerMinisterBuildingPlace 0x41372f(u32[0x4b5f98], slot, u32[0x4b6804 + player * 4], purpose) != 0     # only that territory, or every territory when the site is 0 ; 0x41bb2a-0x41bb40
        u16[slot + 0x44] = 0     # placed: no wish left                           ; 0x41bb42
        u32[0x4b6804 + player * 4] = 0     # and no site; then jumps on to the bars  ; 0x41bb48-0x41bb51
else
    i32 land_group = sx8(i8[u32[0x4b6804 + player * 4] + 0x5d8])     # the site's land group number, kept in the local [ebp - 4] ; 0x41bb53-0x41bb61
    ptr task_force = ComputerTaskForceCreate 0x41cec4(player, land_group, -1, u32[0x4b6804 + player * 4], 1, sx8(i8[slot + 1]))     # region, no enemy, destination the site, kind 1 Expand, weight the War minister's weight ; 0x41bb64-0x41bb7d
    if task_force != 0                                                           ; 0x41bb7f-0x41bb81
        u32[task_force + 0x4] = 0     # Expand purpose 0 housing                  ; 0x41bb83-0x41bb85
        u32[task_force + 0x10] = u32[0x4b6804 + player * 4]     # destination, the site again ; 0x41bb88-0x41bb8f
WarMinisterBarSharesSet 0x41afa1(player)                                         ; 0x41bb92-0x41bb93
ComputerPlayerMinisterWorkersPlace 0x4170ea(player, slot, 0x4b4d60, 0x20e04, 0)     # bars construction, steel, triidium, units and upgrade (bits 2, 9, 10, 11, 17); 0x4b4d60 the colony's territory list ring, first entry; no credits ; 0x41bb98-0x41bba6
frame pop edi; pop esi; pop ebx; pop ecx; pop ebp; ret 8                         ; 0x41bbab-0x41bbb0
```
