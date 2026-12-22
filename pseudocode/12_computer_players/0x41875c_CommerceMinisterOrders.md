# 0x41875c CommerceMinisterOrders
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41875c |
| Name | CommerceMinisterOrders |
| Range | 0x41875c-0x41881c 192 sha256:a636301c57ab2d7ed846d6fda251388ce3ad4a27068405250d79b281930deeb0 |
| System | 12 |
| File | 12_computer_players/0x41875c_CommerceMinisterOrders.md |
| Status | written |
| Build order | 26 |
| Tracker | 583 |
| Rules | F33.12 |
| Arguments | stdcall ret 8; player:i32@[ebp+8] (player number); slot:ptr@[ebp+0xc] (the Commerce minister's slot record, player record + 0x5a + 0x56 x 3) |
| Returns | none (eax holds what the last call left; the phase runner 0x412eef does not read it) |
| Reads | 0x4ed50c:player records, 0x25e bytes each (the address is used as a number: player record = 0x4ed50c + player x 0x25e); 0x476920:i32 the Commerce minister's technology wish list (the address is passed to 0x419ae0); 0x4b4ce8:colony summary record of 0x78 bytes (the address is held as the base), + 0x28 (i32 energy stock), + 0x2c (i32 wood stock), + 0x30 (i32 iron stock), + 0x34 (i32 steel stock), + 0x38 (i32 endurium stock), + 0x3c (i32 triidium stock); 0x4b575c:i16 demand entry 2 energy; 0x4b575e:i16 demand entry 3 wood; 0x4b5760:i16 demand entry 4 iron (demand by resource 0x4b5758, 12 values); 0x4b5770:u32 Commerce staffing bar mask (read back for each or and for the call); 0x4b4d60:the colony's territory list ring, first entry (the address is passed as a number) |
| Writes | 0x4b5868:ptr current player record; 0x4b586c:ptr current minister slot (this slot); 0x4b5770:u32 Commerce staffing bar mask, bit 1 << bar code (0x20004 construction and upgrade, or 0x2000 wood, or 0x8000 energy, or 0x618 iron, endurium, steel and triidium); through callees: the research wish (0x419ae0), the buildings placed (0x4183cc), the bar shares sent (0x41844c), workers placed (0x4170ea) |
| Random | none |
| Calls | 0x419ae0 ComputerPlayerResearchWishFromList; 0x4183cc CommerceMinisterListedBuildingsPlace; 0x41844c CommerceMinisterBarSharesSet; 0x4170ea ComputerPlayerMinisterWorkersPlace |
| Called by | ptr@0x470bc0 |
| Data | computer_players.json#tables.minister_wish_lists |
| Tests |  |

## What it does

The Commerce minister's orders step (spec F33.12 .307060): sets the current player and slot globals, its research wish from list 0x476920, places every listed building (0x4183cc), then builds the staffing mask 0x4b5770: construction and upgrade always, wood bars when the wood demand is above the wood stock, energy bars when the energy demand is above the energy stock, and the four metal bars when iron + 5 x steel + 5 x endurium + 10 x triidium (32-bit, wraps) is below the iron demand (all signed, stocks from the colony summary 0x4b4ce8). It then sets its buildings' bar shares (0x41844c) and staffs them with that mask and no credits (0x4170ea).

## How it is used

Commerce's orders pointer in the minister table 0x470b88 (0x470bc0), called by the phase runner 0x412eef in phase 1 with (player, slot); its mask 0x4b5770 is read again by the follow-up 0x41881c.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x41875c-0x418761
ptr slot = argument 2     # the Commerce minister's slot record  ; 0x418762
i32 player = argument 1                                          ; 0x418765
ptr summary = 0x4b4ce8     # colony summary record of 0x78 bytes ; 0x418768
u32[0x4b5868] current_player_record = 0x4ed50c + player * 0x25e     # player records of 0x25e bytes ; 0x41876d-0x418779
u32[0x4b586c] current_minister_slot = slot                       ; 0x41877e
ComputerPlayerResearchWishFromList 0x419ae0(player, 3, 0x476920)     # minister 3 Commerce, its technology wish list ; 0x418784-0x41878c
CommerceMinisterListedBuildingsPlace 0x4183cc()                  ; 0x418791
u32[0x4b5770] commerce_bar_mask = 0x20004     # construction (bar code 2) and upgrade (17) ; 0x418796
if sx16(i16[0x4b575e]) > i32[summary + 0x2c] (signed)     # wood demand (resource 3) above the wood stock ; 0x4187a0-0x4187aa
    u32[0x4b5770] = u32[0x4b5770] | 0x2000     # wood bars (13) ; 0x4187ac
end
if sx16(i16[0x4b575c]) > i32[summary + 0x28] (signed)     # energy demand (resource 2) above the energy stock ; 0x4187b6-0x4187c0
    u32[0x4b5770] = u32[0x4b5770] | 0x8000     # energy bars (15) ; 0x4187c2
end
i32 metal_value = i32[summary + 0x34] * 5 + i32[summary + 0x30] + i32[summary + 0x38] * 5 + i32[summary + 0x3c] * 10     # steel x 5 + iron + endurium x 5 + triidium x 10, wraps ; 0x4187cc-0x4187e5
if metal_value < sx16(i16[0x4b5760]) (signed)     # below the iron demand (resource 4) ; 0x4187e7-0x4187f0
    u32[0x4b5770] = u32[0x4b5770] | 0x618     # iron (3), endurium (4), steel (9) and triidium (10) bars ; 0x4187f2
end
CommerceMinisterBarSharesSet 0x41844c()                          ; 0x4187fc
ComputerPlayerMinisterWorkersPlace 0x4170ea(player, slot, 0x4b4d60, u32[0x4b5770], 0)     # colony's territory list ring; the mask; no credits ; 0x418801-0x418810
frame pop edi; pop esi; pop ebx; pop ebp; ret 8     # eax holds what the last call left ; 0x418815-0x418819
```
