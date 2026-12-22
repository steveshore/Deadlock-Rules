# 0x44dd41 TechnologyResearchCost
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44dd41 |
| Name | TechnologyResearchCost |
| Range | 0x44dd41-0x44dd4f 14 sha256:75e0830492d09509cce6fcddeaf4994c79a7c8bfd908940aeb37090406a12dff |
| System | 13 |
| File | 13_interface/0x44dd41_TechnologyResearchCost.md |
| Status | written |
| Build order | 0 |
| Tracker | 1714 |
| Rules | F37.5 |
| Arguments | stdcall ret 8; player:ptr@[ebp+8] (player record; not read); technology:ptr@[ebp+0xc] (technology record, 0x28 bytes from 0x498be4) |
| Returns | i32@eax the technology's Research Cost (technology + 0x1e, read signed) |
| Reads | technology + 0x1e (i16 research cost) |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x4242c8 StatsBarResearchDraw; 0x427695 SkirineenTechnologyDialogOfferDescriptionShow; 0x44dd4f TechnologyResearchTurnsToComplete; 0x44df27 ResearchProgressOfPlayerAdvance; 0x45aae7 ResearchDialogTechnologyDetailsShow |
| Data | technologies.csv |
| Tests | T3-0x44dd41-01 |

## What it does

Gives a technology's research cost, technology record + 0x1e read as a signed 16-bit number. The player argument is taken but not read, so the cost is the same for every colony.

## Pseudocode

```
frame push ebp; mov ebp, esp                                 ; 0x44dd41-0x44dd42
ptr technology = argument 2     # technology record; argument 1 (the player record) is not read ; 0x44dd44
return sx16(i16[technology + 0x1e])     # Research Cost     ; 0x44dd47
frame pop ebp; ret 8                                         ; 0x44dd4b-0x44dd4c
```
