# 0x45c62d LandingFirstAllowedTerritory
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45c62d |
| Name | LandingFirstAllowedTerritory |
| Range | 0x45c62d-0x45c66a 61 sha256:1dd1625037a54cc564e68df4add7f6d918318d24026ae5362e40a85385d794ce |
| System | 1 |
| File | 01_setup_world/0x45c62d_LandingFirstAllowedTerritory.md |
| Status | written |
| Build order | 0 |
| Tracker | 2002 |
| Rules | F29.1 |
| Arguments | cdecl; none |
| Returns | i32@eax index of the first territory, from 0 in map order, that is unowned, land, in use and neither an unusable slot nor barred for landing; -1 when there is none |
| Reads | 0x47fb68:i16 territory count; 0x4f241e territory records, 0x6ce bytes each: territory+0x1c:u32 flags (0x4 barred for landing, 0x100 unusable slot), territory+0x20:i8 owner (-1 none), territory+0x21:u8 terrain (0 ocean), territory+0x7e:u8 in use |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x45c66a LandingPickPrepare |
| Data | none |
| Tests |  |

## What it does

Finds the first territory a human may land on: unowned (owner -1), not ocean, in use (+0x7e), and with neither flag 0x100 (unusable slot) nor flag 0x4 (barred for landing); returns its index, or -1 when there is none.

## How it is used

The landing screen 0x45c66a calls it after LandingBarredTerritoriesMark 0x45c58c: it stores the result in 0x4af4d4 and sets flag 0x2 of that territory (the preselected one); -1 makes it redo the marking with only ocean and owned territories barred and call this again.

## Pseudocode

```
i32 index = 0                                                ; 0x45c62d
ptr territory = 0x4f241e     # territory records, 0x6ce bytes each ; 0x45c62f
while index <= sx16(i16[0x47fb68]) (signed)     # 0x47fb68 territory count; the jump goes to this test first; runs for index 0 through the count itself ; 0x45c634, 0x45c65b-0x45c664
{
    i32 owner = sx8(i8[territory + 0x20])                    ; 0x45c636
    if owner + 1 == 0     # not owned (owner -1)             ; 0x45c63a-0x45c63b
    {
        if u8[territory + 0x21] != 0     # land (terrain 0 is ocean) ; 0x45c63d-0x45c641
        {
            if u8[territory + 0x7e] != 0     # in use        ; 0x45c643-0x45c647
            {
                if (u32[territory + 0x1c] & 0x104) == 0     # neither an unusable slot (0x100) nor barred for landing (0x4) ; 0x45c649-0x45c650
                {
                    return index     # plain ret, no arguments ; 0x45c652-0x45c654
                }
            }
        }
    }
    index = index + 1                                        ; 0x45c655
    territory = territory + 0x6ce                            ; 0x45c656
}
return -1     # none; eax = eax | 0xffffffff, then plain ret ; 0x45c666-0x45c669
```
