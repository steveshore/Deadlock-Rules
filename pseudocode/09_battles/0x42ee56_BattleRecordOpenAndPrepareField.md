# 0x42ee56 BattleRecordOpenAndPrepareField
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42ee56 |
| Name | BattleRecordOpenAndPrepareField |
| Range | 0x42ee56-0x42ef3b 229 sha256:2e49e79266285ba9b53200b24c8b53d70b8b528aab23c65e337e109446f83a92 |
| System | 9 |
| File | 09_battles/0x42ee56_BattleRecordOpenAndPrepareField.md |
| Status | written |
| Build order | 1 |
| Tracker | 1001 |
| Rules | F20.1 |
| Arguments | stdcall ret 0x10; territory:ptr@[ebp+8] (territory record of the battle); defender:u16@[ebp+0xc] (defending player number); attacker:u16@[ebp+0x10] (attacking player number); settlement_field:u32@[ebp+0x14] (1: fill the field from the settlement squares; 0: open field, from 0x42f3cd for an ocean territory and from the border battle 0x42ef7e and the invader melee 0x42f142) |
| Returns | none |
| Reads | 0x4bfdb8:u32 battle record count; 0x4d03c4:ptr battle records (32 records of 0x68 bytes; the address is used as the base); battle record + 0x0 (i16 battle seed, put in by the battles step 0x42fbd6); territory + 0x21 (u8 terrain: 0 ocean) |
| Writes | 0x4bfdc0:u32 battle tick = 0; 0x4bfdc4:i32 end tick = -1; 0x4bfdd0:u32 defenders alive = 0; 0x4bfdcc:u32 attackers alive = 0; 0x4d10c4:ptr current battle record = the new record; 0x4bfdb8:u32 battle record count + 1; 0x4d1864:i32 battle random seed = record + 0x0; battle record + 0x2 (ptr territory), + 0x6 (u16 defending player), + 0x8 (u16 attacking player), + 0xa (u8 player mask of the colonies in the battle = 0), + 0xb (u8 settlement field flag), + 0x58 (ptr first battle unit = 0), + 0x5c (ptr last battle unit = 0), + 0x60 (ptr first battle building = 0), + 0x64 (ptr last battle building = 0); 0x4d10cc-0x4d12b2 battle field, 27 columns x 18 rows of 1 byte (the address is also used as a number): all 0, then all 0x60 (water) on an ocean territory, when settlement_field is 0; 0x4d12b2-0x4d1498 fortification cover layer, 27 x 18 bytes (the address is also used as a number): all 0, when settlement_field is 0 (the settlement fill 0x42c2bd clears both itself) |
| Random | none |
| Calls | 0x42c2bd BattleFieldFillFromSettlementSquares; 0x45f34c |
| Called by | 0x42ef7e BorderBattleOfCrossingArmiesFight; 0x42f142 InvaderColoniesPairBattleFight; 0x42f3cd TerritoryMainBattleSetUpAndRun |
| Data | none |
| Tests | T3-0x42ee56-01 |

## What it does

Opens the next battle record (spec F20.1 .232031, F20.5 .286617): resets the battle tick, end tick and alive counts, takes record 0x4d03c4 + 0x68 x count as the current battle (0x4d10c4) and counts it, stores the territory, defending and attacking players and the settlement field flag, empties its unit and building lists and player mask, and loads the battle's random seed from the record's first 16-bit value. Then the field is filled from the territory's settlement squares (0x42c2bd) when settlement_field is not 0; otherwise the field and the cover layer are set to 0 and, on an ocean territory (+0x21 = 0), every field cell to 0x60 (cell type 6, water).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi              ; 0x42ee56-0x42ee5a
u32 settlement_field = argument 4     # 1: fill the field from the settlement squares ; 0x42ee5b
ptr territory = argument 1     # territory record             ; 0x42ee5e
ptr record_pointer = 0x4d10c4     # the address of the current battle record pointer ; 0x42ee61
u32[0x4bfdc0] battle_tick = 0                                 ; 0x42ee66-0x42ee68
i32[0x4bfdc4] end_tick = -1     # not set: both sides stand   ; 0x42ee6e
u32[0x4bfdd0] defenders_alive = 0                             ; 0x42ee78-0x42ee7a
u32[0x4bfdcc] attackers_alive = 0                             ; 0x42ee80
ptr record = 0x4d03c4 + u32[0x4bfdb8] * 0x68     # next free battle record (signed product, lower 32 bits kept); no check against the 32 records (the count is 0 to 31 here in play: 0x42c88a sets it back to 0 once it reaches 32, 0x42cee3-0x42ceee) ; 0x42ee86-0x42ee8d
u32[record_pointer] = record     # 0x4d10c4 current battle record; every field below is written through the pointer read again from 0x4d10c4 (0x42ee9b-0x42eed7), not through a kept copy: the same record for a count of 0 to 31, but at a count of 32 the record is 0x4d10c4 itself, the territory written at + 0x2 replaces the pointer's high word and the next field goes to that address (the exe faults at 0x42eea6) ; 0x42ee93
u32[0x4bfdb8] battle_record_count = u32[0x4bfdb8] + 1         ; 0x42ee95
u32[u32[record_pointer] + 0x2] = territory     # the pointer read again from 0x4d10c4, as for each field below ; 0x42ee9b-0x42ee9d
u16[u32[record_pointer] + 0x6] = trunc16(argument 2)     # defending player ; 0x42eea0-0x42eea6
u16[u32[record_pointer] + 0x8] = trunc16(argument 3)     # attacking player ; 0x42eeaa-0x42eeb0
u8[u32[record_pointer] + 0xb] = trunc8(settlement_field)              ; 0x42eeb4-0x42eeb6
u32[u32[record_pointer] + 0x5c] = 0     # last battle unit             ; 0x42eeb9-0x42eebd
u32[u32[record_pointer] + 0x58] = 0     # first battle unit            ; 0x42eec0-0x42eec2
u32[u32[record_pointer] + 0x64] = 0     # last battle building         ; 0x42eec5-0x42eec9
u32[u32[record_pointer] + 0x60] = 0     # first battle building        ; 0x42eecc-0x42eece
u8[u32[record_pointer] + 0xa] = 0     # player mask of the colonies in the battle ; 0x42eed1-0x42eed3
i32[0x4d1864] battle_seed = sx16(i16[u32[record_pointer] + 0x0])     # the battle's random seed, put in the record before (0x42fbd6) ; 0x42eed7-0x42eedc
if settlement_field != 0                                      ; 0x42eee1-0x42eee3
    BattleFieldFillFromSettlementSquares 0x42c2bd(territory + 0x140)     # the territory's 36 square records; then jumps to the frame exit ; 0x42eee5-0x42eef1
else
    call 0x45f34c(0x4d10cc, 0, 0x1e6)     # memset (cdecl): battle field, 27 x 18 cells, to 0 (clear terrain) ; 0x42eef3-0x42ef04
    call 0x45f34c(0x4d12b2, 0, 0x1e6)     # memset (cdecl): fortification cover layer, 27 x 18 cells, to 0 ; 0x42ef07-0x42ef18
    if u8[territory + 0x21] == 0     # terrain: ocean         ; 0x42ef1b-0x42ef1f
        call 0x45f34c(0x4d10cc, 0x60, 0x1e6)     # memset (cdecl): every cell type 6, water ; 0x42ef21-0x42ef32
    end
end
frame pop esi; pop ebx; pop ebp; ret 0x10                     ; 0x42ef35-0x42ef38
```
