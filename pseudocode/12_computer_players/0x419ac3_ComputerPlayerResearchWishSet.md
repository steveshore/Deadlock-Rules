# 0x419ac3 ComputerPlayerResearchWishSet
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x419ac3 |
| Name | ComputerPlayerResearchWishSet |
| Range | 0x419ac3-0x419ae0 29 sha256:a993dbcb2ebc01a18245707a9d1da1da3f15b1a2a8e7d4cdf6e189d0cd2ddc0a |
| System | 12 |
| File | 12_computer_players/0x419ac3_ComputerPlayerResearchWishSet.md |
| Status | written |
| Build order | 0 |
| Tracker | 607 |
| Rules | F33.1 |
| Arguments | stdcall ret 0xc; player:i32@[ebp+8] (player number 0 to 6); minister:i32@[ebp+0xc] (minister id 0 to 5); technology:u32@[ebp+0x10] (technology number) |
| Returns | none |
| Reads | none |
| Writes | 0x4b58f0:u32 research wishes (0x4b58f0 + 24 x player + 4 x minister) |
| Random | none |
| Calls | none |
| Called by | 0x419ae0 ComputerPlayerResearchWishFromList |
| Data | none |
| Tests |  |

## What it does

Stores the technology as the research wish of the given minister of the given player (F33.1).

## How it is used

Called by the wish routine 0x419ae0, which passes the first technology on the minister's wish list that the colony may research and doesn't know.

## Pseudocode

```
frame push ebp; mov ebp, esp                                 ; 0x419ac3-0x419ac4
ptr player_wishes = 0x4b58f0 + argument 1 * 24     # research wishes row of the player ; 0x419ac6-0x419acc
i32 minister = argument 2                                    ; 0x419ad3
u32 technology = argument 3                                  ; 0x419ad6
u32[player_wishes + minister * 4] = technology               ; 0x419ad9
frame pop ebp; ret 0xc                                       ; 0x419adc-0x419add
```
