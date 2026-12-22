# 0x4435f8 ColonyStockTotalsSum
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4435f8 |
| Name | ColonyStockTotalsSum |
| Range | 0x4435f8-0x44364a 82 sha256:98266d664a7996f6d6ea044fe603254037afb249dd1d6fbfb07affd928a375d6 |
| System | 13 |
| File | 13_interface/0x4435f8_ColonyStockTotalsSum.md |
| Status | written |
| Build order | 0 |
| Tracker | 1437 |
| Rules | UI U6.3; F33.6 (.298050) |
| Arguments | stdcall ret 8; colony:i32@[ebp+8] (player number 0 to 6); totals:ptr@[ebp+0xc] (11 signed 32-bit totals, filled here) |
| Returns | none (eax is left as the territory count) |
| Reads | 0x47fb68:i16 territory count; 0x4f241e:territory records (0x6ce bytes each, territory n at 0x4f241e + n x 0x6ce; the address is used as a number); territory + 0x20 (i8 owner, -1 none), + 0x3a + 4 x resource (i32 stock of resources 0 to 10) |
| Writes | totals + 4 x resource (i32 sum of the colony's stock of each resource 0 to 10, cleared first) |
| Random | none |
| Calls | 0x45f34c |
| Called by | 0x412aa2 ComputerPlayerBudgetAllocate; 0x414af8 MinisterStatsDebugDialogFill; 0x44364a; 0x4436ab ColonyStockTotalsCoverAmount |
| Data | none |
| Tests | T3-0x4435f8-01 |

## What it does

Fills the 11 totals with the colony's stocks: it clears them, then for every territory 1 to the territory count whose owner (+0x20) is the colony adds the territory's eleven stocks (+0x3a, Money to Art) into them, each sum wrapping at 32 bits (spec F33.6 .298050).

## How it is used

The computer players' budget allocator 0x412aa2 then puts the player's credits in place of the Money total (0x412acb); the minister statistics debug dialog 0x414af8 shows the totals; 0x4436ab tests whether the totals cover an amount (the metal value for Iron); 0x44364a, which nothing calls, compares them with a list of needs.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                 ; 0x4435f8-0x4435fc
ptr totals = argument 2     # 11 signed 32-bit stock totals, filled here ; 0x4435fd
call 0x45f34c(totals, 0, 0x2c)     # memset: clear the 11 totals (44 bytes) ; 0x443600-0x44360a
i32 territory_number = 1                                         ; 0x44360d
while territory_number <= sx16(i16[0x47fb68]) (signed)     # territory count; the code jumps to this test first ; 0x443612, 0x443639-0x443642
    ptr territory = 0x4f241e + territory_number * 0x6ce     # territory record (signed product, lower 32 bits kept) ; 0x443614-0x44361a
    if sx8(i8[territory + 0x20]) == argument 1     # owner is the colony; owner -1 (none) never matches ; 0x443620-0x443627
        i32 resource = 0                                         ; 0x443629
        while resource < 11 (signed)     # tested at the end of each pass; the first pass always runs ; 0x443633-0x443636
            i32 stock = i32[territory + 0x3a + resource * 4]     ; 0x44362b
            i32[totals + resource * 4] = i32[totals + resource * 4] + stock     # wraps ; 0x44362f
            resource = resource + 1                              ; 0x443632
        end
    end
    territory_number = territory_number + 1                      ; 0x443638
end
frame pop esi; pop ebx; pop ebp; ret 8                           ; 0x443644-0x443647
```
