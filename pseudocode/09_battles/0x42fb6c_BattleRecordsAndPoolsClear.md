# 0x42fb6c BattleRecordsAndPoolsClear
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42fb6c |
| Name | BattleRecordsAndPoolsClear |
| Range | 0x42fb6c-0x42fbd6 106 sha256:40e8de1748e75f46a780f363395ce6efe48ddf7b51540a2f4beb20ca9650e9c3 |
| System | 9 |
| File | 09_battles/0x42fb6c_BattleRecordsAndPoolsClear.md |
| Status | written |
| Build order | 0 |
| Tracker | 1014 |
| Rules | F23.3 |
| Arguments | cdecl, no arguments read |
| Returns | none |
| Reads | none |
| Writes | 0x4bfdb8:u32 battle record count = 0; 0x4bfdd4:u8 x 0xb7c0 battle unit pool (840 entries of 0x38 bytes) cleared to 0; 0x4cb59c:u8 x 0x4e20 battle building pool (1,000 entries of 0x14 bytes) cleared to 0; 0x4d03c4:u8 x 0xd00 battle records (32 of 0x68 bytes) cleared to 0; 0x4cb594:u32 next battle unit index = 0; 0x4cb598:u32 battle unit index limit = 839; 0x4d03bc:u32 next battle building index = 0; 0x4d03c0:u32 battle building index limit = 999 |
| Random | none |
| Calls | 0x45f34c |
| Called by | 0x42fbd6 EndOfTurnBattlesStep; 0x44195c GameVariablesReset |
| Data | none |
| Tests | T3-0x42fb6c-01 |

## What it does

Clears this turn's battles (spec F23.3 .198867): the battle record count is set to 0, the battle unit pool, the battle building pool and the 32 battle records are filled with zero bytes (C runtime 0x45f34c), the next free index of each pool is set to 0 and their limits to 839 (units) and 999 (buildings).

## How it is used

Called at step 4 of each turn by the battles step 0x42fbd6, and at each new game by 0x44195c (at 0x441a4a).

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x42fb6c-0x42fb6d
u32[0x4bfdb8] battle record count = 0                            ; 0x42fb6f-0x42fb71
call 0x45f34c(0x4bfdd4, 0, 0xb7c0)     # memset (C runtime): battle unit pool, 840 entries of 0x38 bytes ; 0x42fb76-0x42fb87
call 0x45f34c(0x4cb59c, 0, 0x4e20)     # memset: battle building pool, 1,000 entries of 0x14 bytes ; 0x42fb8a-0x42fb9b
call 0x45f34c(0x4d03c4, 0, 0xd00)     # memset: battle records, 32 of 0x68 bytes ; 0x42fb9e-0x42fbaf
u32[0x4cb594] next battle unit index = 0                         ; 0x42fbb2-0x42fbb4
u32[0x4cb598] battle unit index limit = 0x347     # 839          ; 0x42fbb9
u32[0x4d03bc] next battle building index = 0                     ; 0x42fbc3-0x42fbc5
u32[0x4d03c0] battle building index limit = 0x3e7     # 999      ; 0x42fbca
frame pop ebp; ret                                               ; 0x42fbd4-0x42fbd5
```
