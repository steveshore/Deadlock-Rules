# 0x415a84 ComputerPlayerBlackMarketNeedsSet
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x415a84 |
| Name | ComputerPlayerBlackMarketNeedsSet |
| Range | 0x415a84-0x415af6 114 sha256:17ab3b39c1e7dabe5cfae740ed4d0fe5f8f38376b65625ec2654bb3b4f995de5 |
| System | 12 |
| File | 12_computer_players/0x415a84_ComputerPlayerBlackMarketNeedsSet.md |
| Status | written |
| Build order | 1 |
| Tracker | 530 |
| Rules | F33.16 |
| Arguments | stdcall ret 4; player:i32@[ebp+8] (player number) |
| Returns | none |
| Reads | 0x4b4cec:i32 colony stats + 4 colonists (stats block 0x4b4ce8) |
| Writes | 0x4b5470-0x4b549c:i32 x 11 set to 0; 0x4b5444-0x4b5470:i32 x 11 set to 0; 0x4b5414-0x4b5444:i32 x 12 the ministers' summed requests per resource, the need (set to 0, then filled by 0x412555); 0x4b53e4-0x4b5414:i32 x 12 the ministers' summed grants (set to 0, then filled by 0x412555); 0x4b5418:i32 the food need (requested total 1) = 5 x (colonists / 100) |
| Random | none |
| Calls | 0x45f34c; 0x412555 ComputerPlayerMinisterGrantsAndRequestsSum |
| Called by | 0x415cb8 ComputerPlayerBlackMarketTrade |
| Data | none |
| Tests |  |

## What it does

Sets the needs for the black-market trading (spec .353955): clears four buffers (C runtime memset 0x45f34c), sums the six ministers' grants into 0x4b53e4 and requests into 0x4b5414 (ComputerPlayerMinisterGrantsAndRequestsSum 0x412555), then replaces the food need by 5 x (colonists / 100), the division signed and rounding toward zero.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x415a84-0x415a85
call 0x45f34c(0x4b5470, 0, 0x2c)     # C runtime memset: 11 x 32-bit set to 0 ; 0x415a87-0x415a95
call 0x45f34c(0x4b5444, 0, 0x2c)     # C runtime memset: 11 x 32-bit set to 0 ; 0x415a98-0x415aa6
call 0x45f34c(0x4b5414, 0, 0x30)     # C runtime memset: the 12 requested totals set to 0 ; 0x415aa9-0x415ab7
call 0x45f34c(0x4b53e4, 0, 0x30)     # C runtime memset: the 12 granted totals set to 0 ; 0x415aba-0x415ac8
ComputerPlayerMinisterGrantsAndRequestsSum 0x412555(argument 1, 0x4b53e4, 0x4b5414)     # sums over the player's six ministers: granted into 0x4b53e4, requested (the need) into 0x4b5414 ; 0x415acb-0x415ad8
i32 colonists = i32[0x4b4cec]     # colony stats + 4: the colony's colonists ; 0x415add
i32 hundreds = colonists / 100     # signed, rounds toward zero; remainder not used ; 0x415ae2-0x415ae8
i32[0x4b5418] = hundreds * 5     # the food need (requested total 1) replaced by 5 per full 100 colonists ; 0x415aea-0x415aed
frame pop ebp; ret 4                                             ; 0x415af2-0x415af3
```
