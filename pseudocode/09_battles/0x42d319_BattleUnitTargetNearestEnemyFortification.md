# 0x42d319 BattleUnitTargetNearestEnemyFortification
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42d319 |
| Name | BattleUnitTargetNearestEnemyFortification |
| Range | 0x42d319-0x42d423 266 sha256:f4e238a6c007d5ca9077ba10f21df1e33cd18f7b1f7e18737f459ae96c4fee2f |
| System | 9 |
| File | 09_battles/0x42d319_BattleUnitTargetNearestEnemyFortification.md |
| Status | written |
| Build order | 2 |
| Tracker | 981 |
| Rules | F20.2 |
| Arguments | stdcall ret 8; chooser:ptr@[ebp+8] (battle unit record choosing a target); in_range_only:u32@[ebp+0xc] (not 0: only fortifications within the chooser's squared range) |
| Returns | u32@eax the squared distance to the fortification chosen, or 0xffffffff (-1) when none |
| Reads | 0x4d10c4:ptr current battle record (+ 0x58 first battle unit record); 0x49854b:i8 unit table byte 11 class (24-byte records from 0x498540); chooser + 0x4 (u32 unit type), + 0x18 (u8 side), + 0x19 (i8 column), + 0x1a (i8 row); battle unit + 0x4 (u32 unit type), + 0x17 (u8 alive), + 0x18 (u8 side), + 0x19 (i8 column), + 0x1a (i8 row), + 0x1e (i16 damage), + 0x30 (ptr next battle unit record) |
| Writes | chooser + 0x28 (ptr unit target: the fortification chosen, or 0); 0x4d1868:u32 squared distance to the target (0xffffffff when none) |
| Random | none |
| Calls | 0x42d26d BattleUnitPickedByEnoughWarheads; 0x423f6e RangeSquaredOfBattleUnit; 0x423d6c DefenseOfBattleUnit |
| Called by | 0x42d423 BattleUnitBuildingTargetChoose |
| Data | units.csv |
| Tests | T3-0x42d319-01 |

## What it does

Attack Forts target choice (spec F20.2 .236088): over the battle unit list, takes the nearest living fortification (class 10) of the other side by dx x dx + dy x dy, compared unsigned; with in_range_only set, a fort farther than the chooser's squared range 0x423f6e is skipped; a warhead chooser skips a fort that BattleUnitPickedByEnoughWarheads 0x42d26d reports. On equal distance a fort replaces the choice when its defense left (0x423d6c minus damage + 0x1e, unsigned) is below the lowest defense left recorded at an earlier tie. It stores the choice as the chooser's unit target, and the distance in 0x4d1868 and eax.

## How it is used

Called only by the building target choice 0x42d423 (at 0x42d484) for a unit on order 18 Attack Forts, with 0x42d423's own second argument; when the result is not -1, 0x42d423 returns 0x4d1868. 0x42d423 is reached from the warhead choice 0x42d7ae (0x42d9ff, second argument 0), which is how a warhead chooser can come here.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x1c; push ebx; push esi; push edi ; 0x42d319-0x42d321
ptr chooser = argument 1     # battle unit record choosing a target ; 0x42d322
i32 chooser_class = sx8(i8[0x49854b + u32[chooser + 0x4] * 24])     # unit table byte 11 class (index type x 3, then x 8) ; 0x42d325-0x42d32b
i32 chooser_is_warhead = 1 if chooser_class == 9 else 0     # sete al, then eax & 1 (the upper bits of eax are 0 already) ; 0x42d333-0x42d33c
ptr best = 0     # the fortification chosen so far               ; 0x42d33f-0x42d341
u32 best_distance_squared = 0xffffffff     # nearest so far, compared unsigned ; 0x42d344
u32 best_defense_left = 0xffffffff     # least defense left at that distance, compared unsigned ; 0x42d34b
ptr battle = u32[0x4d10c4]     # current battle record           ; 0x42d352
ptr fort = u32[battle + 0x58]     # first battle unit record     ; 0x42d357
while fort != 0     # tested once before the first pass and at the end of each pass ; 0x42d35a-0x42d35c, 0x42d401-0x42d403
    i32 class = sx8(i8[0x49854b + u32[fort + 0x4] * 24])     # unit table byte 11 class ; 0x42d362-0x42d368
    if class == 10 and u8[fort + 0x17] != 0 and u8[fort + 0x18] != u8[chooser + 0x18]     # a living fortification of the other side ; 0x42d370-0x42d385
        # a warhead skips a fort already picked by enough warheads; the call is made only for a warhead
        if chooser_is_warhead == 0 or BattleUnitPickedByEnoughWarheads 0x42d26d(fort) == 0 ; 0x42d387-0x42d395
            i32 fort_row = sx8(i8[fort + 0x1a])                  ; 0x42d397-0x42d39b
            i32 fort_column = sx8(i8[fort + 0x19])               ; 0x42d39e-0x42d3a2
            i32 dx = sx8(i8[chooser + 0x19]) - fort_column       ; 0x42d3a5-0x42d3ab
            i32 dy = sx8(i8[chooser + 0x1a]) - fort_row          ; 0x42d3ae-0x42d3b5
            i32 distance_squared = dx * dx + dy * dy     # both products signed, lower 32 bits kept (the second by one-operand imul, upper half in edx dropped) ; 0x42d3b8-0x42d3c3
            # with argument 2 set, only fortifications within the chooser's range (distance squared not above it, signed)
            if argument 2 == 0 or distance_squared <= RangeSquaredOfBattleUnit 0x423f6e(chooser) (signed) ; 0x42d3c5-0x42d3d3
                if distance_squared < best_distance_squared (unsigned)     # nearer ; 0x42d3d5-0x42d3d8
                    best_distance_squared = distance_squared     ; 0x42d3da
                    best = fort     # best_defense_left is not reset ; 0x42d3dd-0x42d3e0
                else if distance_squared == best_distance_squared ; 0x42d3e2-0x42d3e5
                    u32 defense_left = DefenseOfBattleUnit 0x423d6c(fort) - sx16(i16[fort + 0x1e])     # defense minus damage ; 0x42d3e7-0x42d3f1
                    if defense_left < best_defense_left (unsigned)     # equal distance: less defense left wins ; 0x42d3f3-0x42d3f6
                        best_defense_left = defense_left         ; 0x42d3f8
                        best = fort                              ; 0x42d3fb
                    end
                end
            end
        end
    end
    fort = u32[fort + 0x30]     # next battle unit record        ; 0x42d3fe
end
u32[chooser + 0x28] = best     # unit target: the fortification chosen, or 0 when none ; 0x42d409-0x42d40c
u32[0x4d1868] = best_distance_squared     # squared distance to the target ; 0x42d40f-0x42d412
return best_distance_squared     # 0xffffffff (-1) when none was found ; 0x42d417
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 8     ; 0x42d41a-0x42d420
```
