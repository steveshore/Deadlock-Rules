# 0x44dfc4 ResearchChoiceOfPlayerSet
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44dfc4 |
| Name | ResearchChoiceOfPlayerSet |
| Range | 0x44dfc4-0x44dfdc 24 sha256:c3579788023d32bb852a7c04648e2a9d6cbf73cabe435506047bb351c939f209 |
| System | 7 |
| File | 07_research/0x44dfc4_ResearchChoiceOfPlayerSet.md |
| Status | written |
| Build order | 0 |
| Tracker | 1719 |
| Rules | F24.2 |
| Arguments | stdcall ret 8; player:u32@[ebp+8] (player number); technology:u8@[ebp+0xc] (technology number, low 8 bits of the argument) |
| Returns | none (al holds the technology; the rest of eax is as the caller left it) |
| Reads | none |
| Writes | 0x4ed546:u8 player records + 0x3a technology being researched (0x25e-byte records from 0x4ed50c, indexed by player) |
| Random | none |
| Calls | none |
| Called by | 0x445e2f ReceiveResearchChoice; 0x445e48 SendResearchChoice |
| Data | none |
| Tests |  |

## What it does

Stores a technology number as the technology the player is researching: the byte at player record + 0x3a (0x4ed50c + player x 0x25e). Only the low 8 bits of the argument are kept.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x44dfc4-0x44dfc5
u8 technology = u8 argument 2                                    ; 0x44dfc7
i32 record_offset = argument 1 * 0x12f     # signed, lower 32 bits kept; x 2 below gives the 0x25e-byte player record ; 0x44dfca
u8[0x4ed546 + record_offset * 2] = technology     # player records 0x4ed50c + 0x3a: technology being researched ; 0x44dfd1
frame pop ebp; ret 8                                             ; 0x44dfd8-0x44dfd9
```
