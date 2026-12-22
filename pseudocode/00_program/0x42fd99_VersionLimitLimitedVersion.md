# 0x42fd99 VersionLimitLimitedVersion
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42fd99 |
| Name | VersionLimitLimitedVersion |
| Range | 0x42fd99-0x42fdf4 91 sha256:7a4fdbeb4fa0ecc85711b440f4edb8b38ca2f28c82aa0ad18dd046a0029d1235 |
| System | 0 |
| File | 00_program/0x42fd99_VersionLimitLimitedVersion.md |
| Status | written |
| Build order | 0 |
| Tracker | 1017 |
| Rules | Appendix: Data tables (0x479338); Game setup |
| Arguments | stdcall ret 4; key:u32@[ebp+8] (version limit key: 1 players, 2 Planet Types, 3 technology level, 4 Victory choices, 5 computer skills, 6 Load Game; callers pass 1 to 6) |
| Returns | i32@eax the limited version's limit for the key: keys 1 to 6 give 2, 2, 3, 2, 4, 0; key 0 or above 6 (unsigned) gives 0 |
| Reads | none |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x42fdf4 VersionLimitFullGame; 0x42fe65 CopyProtectionCheck; ptr@0x479338; ptr in 0x42fc40; ptr in 0x436b07 |
| Data | setup.json#tables.version_limits |
| Tests | T3-0x42fd99-01 |

## What it does

Gives the limited (demo) version's limit for a version limit key through its jump table 0x42fdab: key 1 gives 2 (at most 3 players), key 2 gives 2 (Small and Medium Planet Types), key 3 gives 3 (highest visible technology level), key 4 gives 2 (Victory up to 3 Cities), key 5 gives 4 (computer skill up to Boosted, no Custom), key 6 gives 0 (no Load Game); key 0 and every key above 6, read unsigned, give 0.

## How it is used

The data value of the limits pointer 0x479338, but start-up always replaces it with the full-game routine 0x42fdf4 (0x4407fc), and the only code that sets it back, 0x42fc40, is never called, so in v1.31 it is reached only directly: by the copy check 0x42fe65, which calls it with keys 1, 3, 2, 5, 4, 6 and expects 2, 3, 2, 4, 2, 0, and by 0x42fdf4 for key 0 or above 6 (giving 0) or when the pointer does not hold 0x42fdf4. 0x42fc40 and 0x436b07 only compare the pointer with its address (the limited-version test).

## Pseudocode

```
frame push ebp; mov ebp, esp                                   ; 0x42fd99-0x42fd9a
u32 key = argument 1     # version limit key, 1 to 6               ; 0x42fd9c
if key > 6 (unsigned), go to other_key     # a negative key reads as above 6 ; 0x42fd9f-0x42fda2
switch key     # jump table 0x42fdab, 7 entries: case 0 goes to other_key, cases 1 to 6 below ; 0x42fda4
case 1: return 2     # players: key + 1 = 3 caps the player count; each case jumps to the frame exit ; 0x42fdc7-0x42fdcc
case 2: return 2     # Planet Types: Small and Medium offered; the selection index is held to at most 2 ; 0x42fdce-0x42fdd3
case 3: return 3     # highest visible technology level ; 0x42fdd5-0x42fdda
case 4: return 2     # Victory: key - 1 = 1 is the last choice (2 or 3 Cities) ; 0x42fddc-0x42fde1
case 5: return 4     # computer skill: key - 1 = 3 is the last (Hog Tied to Boosted); Custom needs 6 ; 0x42fde3-0x42fde8
case 6: return 0     # Load Game disabled on the start menu    ; 0x42fdea-0x42fdec
end
other_key: return 0     # key 0, or above 6                        ; 0x42fdee
frame pop ebp; ret 4     # returns the limit in eax                ; 0x42fdf0-0x42fdf1
```
