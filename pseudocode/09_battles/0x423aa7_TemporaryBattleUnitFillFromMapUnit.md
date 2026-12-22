# 0x423aa7 TemporaryBattleUnitFillFromMapUnit
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x423aa7 |
| Name | TemporaryBattleUnitFillFromMapUnit |
| Range | 0x423aa7-0x423b25 126 sha256:188d4c94854b9c2998f162201adb44dbc826c16c3afe6c52ce963fef2b9a5c58 |
| System | 9 |
| File | 09_battles/0x423aa7_TemporaryBattleUnitFillFromMapUnit.md |
| Status | written |
| Build order | 0 |
| Tracker | 789 |
| Rules | F11.1 |
| Arguments | stdcall ret 8; map_unit:ptr@[ebp+8] (unit record on the world map); record:ptr@[ebp+0xc] (0x38-byte temporary battle unit record to fill) |
| Returns | none |
| Reads | map_unit + 6 (i8 unit type), + 8 (u8 owner), + 0x24 (u8 battle order), + 0x28 (i16 experience); 0x4ed515:u8 player records + 9 bit 0 colony unpaid (0x25e-byte records from 0x4ed50c) |
| Writes | record + 0 to + 0x37 (all set to 0 first); record + 4 (u32 unit type), + 9 (u8 battle order), + 0xa (u16 experience, at most 1,000), + 0x16 (u8 unpaid flag: 0xff or 0), + 0x18 (u8 side), + 0x28 (u32 unit target, 0) |
| Random | none |
| Calls | 0x45f34c |
| Called by | 0x423b25 AttackOfMapUnit; 0x423b46 DefenseOfMapUnit; 0x423b67 MoveDelayOfMapUnit; 0x423b88 RangeSquaredOfMapUnit; 0x423ba9 FireDelayOfMapUnit; 0x423bca BaseHitChanceOfMapUnit; 0x423beb; 0x423c0c |
| Data | none |
| Tests |  |

## What it does

Fills a temporary battle unit record for a unit on the world map, so the battle value routines can be used outside a battle (spec F11.1 .441671): the record is set to 0, then it takes the unit's type, owner, battle order and experience (at most 1,000), no unit target, and the unpaid flag 0xff when the owner's player record + 9 bit 0 is set, else 0.

## How it is used

Each map-unit value routine (0x423b25 attack, 0x423b46 defense, 0x423b67 move delay, 0x423b88 range, 0x423ba9 fire delay, 0x423bca base hit chance, 0x423beb Berserk, 0x423c0c Juggernaut) fills a 0x38-byte record on its stack with it and passes that record to the battle version.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8; push ebx; push esi ; 0x423aa7-0x423aae
ptr record = argument 2     # the 0x38-byte temporary battle unit record to fill ; 0x423aaf
ptr map_unit = argument 1     # the unit on the world map         ; 0x423ab2
call 0x45f34c(record, 0, 0x38)     # memset: the whole record to 0 (cdecl) ; 0x423ab5-0x423abf
u32[record + 0x4] = sx8(i8[map_unit + 0x6])     # unit type       ; 0x423ac2-0x423ac6
u8[record + 0x18] = u8[map_unit + 0x8]     # side: the owner's player number ; 0x423ac9-0x423acc
i32 experience = sx16(i16[map_unit + 0x28])                      ; 0x423acf-0x423ad3
i32 limit = 1000                                                 ; 0x423ad6
ptr chosen = address of limit                                    ; 0x423add
if limit >= experience (signed), chosen = address of experience     # the smaller of the two ; 0x423ae0-0x423aea
u16[record + 0xa] = u16[chosen]     # experience, at most 1,000 (the low 16 bits of the chosen value) ; 0x423aed-0x423af0
u8[record + 0x9] = u8[map_unit + 0x24]     # battle order         ; 0x423af4-0x423af7
u32[record + 0x28] = 0     # no unit target                       ; 0x423afa-0x423afc
i32 owner = sx8(i8[map_unit + 0x8])                              ; 0x423aff
if (u8[0x4ed515 + owner * 0x25e] & 1) != 0     # player record + 9 bit 0: the colony is unpaid ; 0x423b03-0x423b11
    u8[record + 0x16] = 0xff     # unpaid: attack and defense count at half ; 0x423b13-0x423b17
else
    u8[record + 0x16] = 0                                        ; 0x423b19
end
frame pop esi; pop ebx; pop ecx; pop ecx; pop ebp; ret 8          ; 0x423b1d-0x423b22
```
