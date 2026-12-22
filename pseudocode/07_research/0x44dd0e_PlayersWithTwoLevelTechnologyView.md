# 0x44dd0e PlayersWithTwoLevelTechnologyView
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44dd0e |
| Name | PlayersWithTwoLevelTechnologyView |
| Range | 0x44dd0e-0x44dd41 51 sha256:770c589acc1f744579bd009599086921fa2898d257a63bb11a5b67255454ba56 |
| System | 7 |
| File | 07_research/0x44dd0e_PlayersWithTwoLevelTechnologyView.md |
| Status | written |
| Build order | 0 |
| Tracker | 1713 |
| Rules | Formulas 24 + F24.1 |
| Arguments | cdecl, no arguments read |
| Returns | u32@eax bit mask of player slots 0 to 6 (bit p set when the race of player p has race table row 49 set; 0 to 127) |
| Reads | 0x4ed50e:i8 player records + 2 race (0x25e-byte records from 0x4ed50c, slots 0 to 6); 0x4b88ae:u16 race table row 49 two-level technology view (working table 0x4b8600 + 14 x 49, 16-bit value per race) |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x44de3b TechnologyLearn; 0x44dfdc TechnologyTableReset |
| Data | races.csv |
| Tests | T3-0x44dd0e-01 |

## What it does

Builds a bit mask of the player slots 0 to 6 whose race has race table row 49 (two-level technology view; Maug alone in the standard table) not 0. Every slot is tested, whether in use or not.

## How it is used

Read by the technology learning 0x44de3b to open technologies two steps ahead for the player, and by the technology table reset 0x44dfdc as the visible bits of every level-2 technology (F24.1).

## Pseudocode

```
frame push ebx                                                   ; 0x44dd0e
u32 mask = 0                                                     ; 0x44dd0f
i32 player = 0                                                   ; 0x44dd11
while player < 7 (signed)     # tested at the end of each pass; the first pass always runs ; 0x44dd38-0x44dd3b
    i32 race = sx8(i8[0x4ed50e + player * 0x25e])     # player records + 2 race (imul by 0x12f, then x 2) ; 0x44dd13-0x44dd19
    if u16[0x4b88ae + race * 2] != 0     # race table row 49 two-level technology view (working table 0x4b8600 + 14 x 49) ; 0x44dd21-0x44dd2a
        u32 bit = 1 << player     # shift count is player & 31 ; 0x44dd2c-0x44dd33
        mask = mask | bit                                        ; 0x44dd35
    end
    player = player + 1                                          ; 0x44dd37
end
return mask     # bits 0 to 6, one per player slot              ; 0x44dd3d
frame pop ebx; ret                                               ; 0x44dd3f-0x44dd40
```
