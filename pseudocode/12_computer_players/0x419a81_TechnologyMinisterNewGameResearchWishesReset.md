# 0x419a81 TechnologyMinisterNewGameResearchWishesReset
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x419a81 |
| Name | TechnologyMinisterNewGameResearchWishesReset |
| Range | 0x419a81-0x419ac3 66 sha256:65bb67c204abe04162507ac5502491f41621fb4a9c6d828fba64dfe6078137bd |
| System | 12 |
| File | 12_computer_players/0x419a81_TechnologyMinisterNewGameResearchWishesReset.md |
| Status | written |
| Build order | 0 |
| Tracker | 606 |
| Rules | F33.1 |
| Arguments | cdecl; none |
| Returns | none |
| Reads | 0x476a58:u32 starting research wish of each minister (6 technology numbers 14, 4, 3, 4, 3, 2 by minister id) |
| Writes | 0x4b5998-0x4b59ec:u16 research turn counters (7 players x 6 ministers); 0x4b58f0-0x4b5998:u32 research wishes (7 players x 6 ministers, technology numbers) |
| Random | none |
| Calls | 0x45f34c |
| Called by | 0x412dc2 ComputerPlayerMinistersNewGameStepsRun |
| Data | computer_players.json#tables.minister_start_wishes; technologies.csv |
| Tests | T3-0x419a81-01 |

## What it does

At a new game clears the research turn counters of all 7 players (0x54 bytes from 0x4b5998, 16-bit each) and sets every player's research wish of each minister to its starting wish from 0x476a58 (Defense Energy Deflectors, War Metallurgy, Government Electronics, Commerce Metallurgy, Technology Electronics, Labor Synthetic Fertilizer; F33.1 .293153).

## How it is used

The last of the six ministers' new-game steps run by 0x412dc2 (call 0x412dde); the only one besides War's 0x41b773 that does anything.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi   ; 0x419a81-0x419a86
ptr wishes = 0x4b58f0     # research wishes, 7 players x 6 ministers, 32-bit technology numbers ; 0x419a87
ptr start_wishes = 0x476a58     # starting wish of each minister, 6 32-bit technology numbers ; 0x419a8c
call 0x45f34c(0x4b5998, 0, 0x54)     # memset: clear the research turn counters (7 players x 6 ministers, 16-bit) ; 0x419a91-0x419a9f
i32 player = 0                                               ; 0x419aa2
while player < 7 (signed)     # tested at the end of each pass; the first pass always runs ; 0x419ab9-0x419abc
    i32 minister = 0                                         ; 0x419aa4
    while minister < 6 (signed)     # tested at the end of each pass; the first pass always runs ; 0x419ab3-0x419ab6
        u32[wishes + player * 24 + minister * 4] = u32[start_wishes + minister * 4] ; 0x419aa6-0x419aaf
        minister = minister + 1                              ; 0x419ab2
    end
    player = player + 1                                      ; 0x419ab8
end
frame pop edi; pop esi; pop ebx; pop ebp; ret                ; 0x419abe-0x419ac2
```
