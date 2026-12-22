# 0x419ae0 ComputerPlayerResearchWishFromList
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x419ae0 |
| Name | ComputerPlayerResearchWishFromList |
| Range | 0x419ae0-0x419b33 83 sha256:12ae167d340a68d6789013195f1810352353416ed043adfc565f6e4c428af91a |
| System | 12 |
| File | 12_computer_players/0x419ae0_ComputerPlayerResearchWishFromList.md |
| Status | written |
| Build order | 1 |
| Tracker | 608 |
| Rules | F33.1 |
| Arguments | stdcall ret 0xc; player:i32@[ebp+8] (player number); minister:i32@[ebp+0xc] (minister number: 0 Defense, 1 War, 3 Commerce, 4 Technology, 5 Labor at the call sites); list:ptr@[ebp+0x10] (the minister's wish list: 32-bit technology numbers ended by a 0) |
| Returns | none |
| Reads | list + 4 x position:u32 technology number, positions 0 to 35; 0x498be6:i16 technology table + 2 visible-to-player bits (40-byte records); 0x498be4:i16 technology table + 0 known-by-player bits |
| Writes | none (the wish is stored by 0x419ac3) |
| Random | none |
| Calls | 0x419ac3 ComputerPlayerResearchWishSet |
| Called by | 0x41800c DefenseMinisterOrders; 0x41875c CommerceMinisterOrders; 0x419696 LaborMinisterOrders; 0x419eb9 TechnologyMinisterOrders; 0x41ba63 WarMinisterOrders |
| Data | technologies.csv; computer_players.json#tables.minister_wish_lists |
| Tests |  |

## What it does

Sets the minister's research wish (0x419ac3) to the first technology on its list that the player may research (+2 bit) and does not know (+0 bit); a 0 in the list ends it with wish 0. The walk stops after 36 entries, and then the wish is entry 35 whatever it is; no list is that long (F33.1 .293153).

## How it is used

Called in the orders of the Defense 0x41800c (list 0x4768f4), Commerce 0x41875c (0x476920), Labor 0x419696 (0x476a0c), Technology 0x419eb9 (0x476a44) and War 0x41ba63 (0x476aac) ministers.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                 ; 0x419ae0-0x419ae4
ptr wish_list = argument 3     # the minister's wish list: 32-bit technology numbers ended by a 0 ; 0x419ae5
u32 player_bit = 1 << argument 1     # the shift wraps          ; 0x419ae8-0x419af2
i32 position = 0                                                 ; 0x419af4
while position < 36 (signed)     # tested at the end of each pass; the first pass always runs ; 0x419b1c-0x419b1f
    u32 technology = u32[wish_list + position * 4]               ; 0x419af6
    if technology == 0, go to wish     # end of the list: the wish is 0 ; 0x419af9-0x419afb
    if (sx16(i16[0x498be6 + technology * 40]) & player_bit) != 0     # technology table + 2: the player may research it ; 0x419afd-0x419b0a
        if (sx16(i16[0x498be4 + technology * 40]) & player_bit) == 0, go to wish     # technology table + 0: not yet known ; 0x419b0c-0x419b19
    end
    position = position + 1                                      ; 0x419b1b
end
# after 36 entries with no match the wish is entry 35, whatever it is (no list is that long)
wish: ComputerPlayerResearchWishSet 0x419ac3(argument 1, argument 2, technology)     # argument 2: minister number ; 0x419b21-0x419b28
frame pop esi; pop ebx; pop ebp; ret 0xc                         ; 0x419b2d-0x419b30
```
