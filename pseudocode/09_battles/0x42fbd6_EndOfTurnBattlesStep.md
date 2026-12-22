# 0x42fbd6 EndOfTurnBattlesStep
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42fbd6 |
| Name | EndOfTurnBattlesStep |
| Range | 0x42fbd6-0x42fc40 106 sha256:272f02f0ba1119425254e695245b01af7d66a3160d6038dc22c16d3f4c8c5a5a |
| System | 9 |
| File | 09_battles/0x42fbd6_EndOfTurnBattlesStep.md |
| Status | written |
| Build order | 30 |
| Tracker | 1015;212 |
| Rules | F23.3 + F20.5 |
| Arguments | cdecl; none |
| Returns | none |
| Reads | 0x4ed500:u32 turn number; 0x47fb68:i16 territory count; 0x4f241e:territory records, 0x6ce bytes each (the address is used as a number); 0x4f2aec:territory record 1, the loop start (the address is used as a number); territory + 0x7a (ptr first invader) |
| Writes | 0x478f44:u32 watched battle replay flag = 0; 0x4bfdbc:u32 colony order seed = the turn number (0x42f24a copies it into the battle random seed 0x4d1864); 0x4d03c4:u16 battle records + 0x0 battle random seed (32 records of 0x68 bytes, record r at 0x4d03c4 + 0x68 x r) = a RandomShort draw, 0 to 32,767 |
| Random | second generator xN @0x42fbf7 loop |
| Calls | 0x42fb6c BattleRecordsAndPoolsClear; 0x44066c RandomShort; 0x42f5ee TerritoryBorderBattlesThenMainBattle |
| Called by | 0x442dd1 MainRoutineAndTurnLoop |
| Data | none |
| Tests | T3-0x42fbd6-01 |

## What it does

The battles step of the end of turn (spec F23.3 .198867): clears the watched battle replay flag, clears the battle records and pools (0x42fb6c), keeps the turn number as the seed of the colony order (0x4bfdbc), gives each of the 32 battle records a seed of its own (one RandomShort draw each, 0 to 32,767, kept as a 16-bit value), then for each territory from 1 to the territory count whose invaders list is not empty fights its battles (0x42f5ee).

## How it is used

Called once a turn by the main routine 0x442dd1 at 0x443395 (step 4 of the resolve). Draw order: first its own 32 second-generator draws (RandomShort 0x44066c at 0x42fbf7), one per battle record from 0 to 31 in record order, every turn whether or not a battle is fought; then, territory by territory from 1 up, the draws of TerritoryBorderBattlesThenMainBattle 0x42f5ee (battle-seed steps and UnitExperienceGain 0x451067 second-generator draws, in the order that routine gives); BattleRecordsAndPoolsClear 0x42fb6c draws nothing.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                       ; 0x42fbd6-0x42fbd9
u32[0x478f44] = 0     # watched battle replay flag: battles are fought, not shown ; 0x42fbda-0x42fbdc
BattleRecordsAndPoolsClear 0x42fb6c()                              ; 0x42fbe1
u32[0x4bfdbc] = u32[0x4ed500]     # colony order seed = the turn number ; 0x42fbe6-0x42fbeb
i32 record = 0                                                     ; 0x42fbf0
while record < 32 (signed)     # tested at the end of each pass; the first pass always runs ; 0x42fc07-0x42fc0b
    u32 seed = RandomShort 0x44066c(0x47932e)     # 0 to 32,767; the text "Combat" is passed and never read ; 0x42fbf2-0x42fbf7
    u16[0x4d03c4 + record * 0x68] = trunc16(seed)     # battle record + 0x0: the battle's random seed (product record x 13 x 8) ; 0x42fbfc-0x42fbff
    record = record + 1                                            ; 0x42fc07
end
ptr territory = 0x4f2aec     # territory record 1 (records of 0x6ce bytes from 0x4f241e) ; 0x42fc0d
while territory <= 0x4f241e + sx16(i16[0x47fb68]) * 0x6ce (unsigned)     # up to the last territory (territory count); entered at this test ; 0x42fc12, 0x42fc26-0x42fc3b
    if u32[territory + 0x7a] != 0     # the invaders list is not empty ; 0x42fc14-0x42fc18
        TerritoryBorderBattlesThenMainBattle 0x42f5ee(territory)   ; 0x42fc1a-0x42fc1b
    end
    territory = territory + 0x6ce                                  ; 0x42fc20
end
frame pop ebx; pop ebp; ret                                        ; 0x42fc3d-0x42fc3f
```
