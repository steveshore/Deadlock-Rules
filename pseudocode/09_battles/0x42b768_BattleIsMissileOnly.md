# 0x42b768 BattleIsMissileOnly
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42b768 |
| Name | BattleIsMissileOnly |
| Range | 0x42b768-0x42b7cd 101 sha256:f33b6bb0fba7f88ae7f3bcc1e49ac3d6193aed39114f8e59062736c3422bfd52 |
| System | 9 |
| File | 09_battles/0x42b768_BattleIsMissileOnly.md |
| Status | written |
| Build order | 0 |
| Tracker | 965 |
| Rules | F20.4 |
| Arguments | none |
| Returns | i32@eax 1 when every unit on the battle list is a warhead or no unit on the list is on the defending side, else 0 |
| Reads | 0x4d10c4:ptr current battle record; battle record + 0x6 (i16 defending player), + 0x58 (ptr first battle unit); battle unit + 0x4 (u32 unit type), + 0x18 (u8 side), + 0x30 (ptr next battle unit); 0x49854b:i8 unit table byte 11 class (24-byte records from 0x498540) |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x42c88a BattleTicksRunAndAfterEffectsApply |
| Data | units.csv |
| Tests | T3-0x42b768-01 |

## What it does

Tells after a battle whether it was a missile attack (spec F20.4 .258868): walks the whole battle list, living and dead units alike, and returns 1 when every unit is a warhead (class 9) or no unit's side is the battle's defending player, else 0.

## How it is used

The battle results 0x42c88a call it once the ticks end: 1 picks messages 38 and 39, 0 the defenses-hold or control messages (32/34 or 33/31).

## Pseudocode

```
frame push ebx; push esi                                         ; 0x42b768-0x42b769
i32 all_warheads = 1                                             ; 0x42b76a
i32 defender_has_unit = 0                                        ; 0x42b76f
ptr unit = u32[u32[0x4d10c4] + 0x58]     # battle record pointer; + 0x58 first battle unit ; 0x42b771-0x42b776
while unit != 0     # every unit on the battle list, alive or not ; 0x42b779-0x42b77b, 0x42b7b5-0x42b7b7
    if sx8(i8[0x49854b + u32[unit + 0x4] * 24]) != 9, all_warheads = 0     # unit table byte 11 class: not a warhead ; 0x42b77d-0x42b790
    u32 side = zx8(u8[unit + 0x18])     # the unit's side now (mind control changes it) ; 0x42b792-0x42b794
    if side == sx16(i16[u32[0x4d10c4] + 0x6]), defender_has_unit = 1     # battle record + 6 defending player; sete, and 1, test ; 0x42b797-0x42b7ad
    unit = u32[unit + 0x30]     # next battle unit               ; 0x42b7b2
end
if all_warheads == 0 and defender_has_unit != 0               ; 0x42b7b9-0x42b7bf
    return 0                                                     ; 0x42b7c1-0x42b7c3
end
return 1     # every unit a warhead, or no unit on the defending side ; 0x42b7c5
frame pop esi; pop ebx; ret                                      ; 0x42b7ca-0x42b7cc
```
