# 0x42fdf4 VersionLimitFullGame
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42fdf4 |
| Name | VersionLimitFullGame |
| Range | 0x42fdf4-0x42fe65 113 sha256:e251e5f80b4d2b48b7b5505dbf1df5daff0c5a3b8d474635641caa7a9db6e85c |
| System | 0 |
| File | 00_program/0x42fdf4_VersionLimitFullGame.md |
| Status | written |
| Build order | 1 |
| Tracker | 1018 |
| Rules | Appendix: Data tables (0x479338); Game setup |
| Arguments | stdcall ret 4; key:u32@[ebp+8] (version limit key: 1 players, 2 Planet Types, 3 technology level, 4 Victory choices, 5 computer skills, 6 Load Game; callers pass 1 to 6) |
| Returns | i32@eax the full game's limit for the key: keys 1 to 6 give 7, 5, 10, 5, 6, 1; key 0 or above 6 (unsigned) gives 0 (from 0x42fd99); every key gives the limited version's value when 0x479338 does not hold 0x42fdf4 |
| Reads | 0x479338:u32 version limits routine (compared with 0x42fdf4, this routine) |
| Writes | none |
| Random | none |
| Calls | 0x42fd99 VersionLimitLimitedVersion |
| Called by | ptr in 0x42fdf4; ptr in 0x42fe65; ptr in 0x43d13b; ptr in 0x440f71; ptr in 0x44214a; ptr in 0x442dd1; ptr in 0x4443b5; ptr in 0x444592; ptr in 0x444a4a; ptr in 0x444b09; ptr in 0x44653c; ptr in 0x4466d8; ptr in 0x453338; ptr in 0x459273; ptr in 0x45dec3 |
| Data | setup.json#tables.version_limits |
| Tests | T3-0x42fdf4-01 |

## What it does

Gives the full game's limit for a version limit key through its jump table 0x42fe15: key 1 gives 7 (key + 1 = 8, so the 2 to 7 players are not capped), key 2 gives 5 (all five Planet Types), key 3 gives 10 (every technology level; the black market's technology and arms need 10), key 4 gives 5 (Victory up to 10 Cities), key 5 gives 6 (every computer skill, Custom enabled), key 6 gives 1 (Load Game allowed). Only while the limits pointer 0x479338 holds this routine's own address; otherwise, and for key 0 or any key above 6 read unsigned, it returns 0x42fd99(key), the limited version's value (0 for those keys).

## How it is used

Reached only through the pointer 0x479338, which start-up sets to it before any game (0x4407fc), as do the setup receiver (0x446620) and the copy check (0x42fee1), so in v1.31 its own test always passes. Callers by key: 1, the player cap, Quick Start 0x43d1c4 and Game Options 0x45935f, 0x459381; 2, Quick Start 0x43d154 and Planet Type 0x43d73f, 0x43d765; 3, the technology level cap, ResearchAutomaticPick 0x44ddf4, 0x44de15, TechnologyLearn 0x44de8b, 0x44decd and the Skirineen market 0x45df2a; 4, Quick Start 0x43d1eb and Game Options 0x4593a4, 0x4593c7; 5, Quick Start 0x43d223 and Game Options 0x4593ea, 0x45940d, 0x459550; 6, the start menu 0x45e0c4. The Called by routines (0x43d13b, 0x440f71, 0x44214a, 0x442dd1, 0x4443b5, 0x444592, 0x444a4a, 0x444b09, 0x44653c, 0x4466d8, 0x453338, 0x459273, 0x45dec3, 0x42fe65) take its address to compare with or store in the pointer, the program's full-version test.

## Pseudocode

```
frame push ebp; mov ebp, esp                                   ; 0x42fdf4-0x42fdf5
u32 key = argument 1     # version limit key, 1 to 6               ; 0x42fdf7
if u32[0x479338] version_limits_routine != 0x42fdf4, go to limited     # the pointer is not this routine ; 0x42fdfa-0x42fe05
if key > 6 (unsigned), go to limited     # a negative key reads as above 6 ; 0x42fe07-0x42fe0c
switch key     # jump table 0x42fe15, 7 entries: case 0 goes to limited, cases 1 to 6 below ; 0x42fe0e
case 1: return 7     # players: key + 1 = 8, above the most players (7), so no cap; each case jumps to the frame exit ; 0x42fe31-0x42fe36
case 2: return 5     # Planet Types: all five offered (Small, Medium, Large, Huge, Custom) ; 0x42fe38-0x42fe3d
case 3: return 10     # highest visible technology level; the black market's technology and arms need 10 ; 0x42fe3f-0x42fe44
case 4: return 5     # Victory: key - 1 = 4 is the last choice (10 Cities) ; 0x42fe46-0x42fe4b
case 5: return 6     # computer skill: key - 1 = 5 is the last (Custom), and 6 enables Custom ; 0x42fe4d-0x42fe52
case 6: return 1     # Load Game enabled on the start menu     ; 0x42fe54-0x42fe59
end
limited: i32 limit = VersionLimitLimitedVersion 0x42fd99(key)     # 0 for key 0 or above 6; the limited values when the pointer is not this routine ; 0x42fe5b-0x42fe5c
return limit                                                     ; 0x42fe62
frame pop ebp; ret 4     # returns the limit in eax                ; 0x42fe61-0x42fe62
```
