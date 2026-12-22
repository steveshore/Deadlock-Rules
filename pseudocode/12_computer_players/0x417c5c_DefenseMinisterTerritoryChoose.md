# 0x417c5c DefenseMinisterTerritoryChoose
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x417c5c |
| Name | DefenseMinisterTerritoryChoose |
| Range | 0x417c5c-0x417ef9 669 sha256:a927becde305fad07b49a39f9459921138024b7aa8e8acc388b7405f22fefbf2 |
| System | 12 |
| File | 12_computer_players/0x417c5c_DefenseMinisterTerritoryChoose.md |
| Status | written |
| Build order | 24 |
| Tracker | 570 |
| Rules | F33.9 |
| Arguments | stdcall ret 4; player:i32@[ebp+8] (player number) |
| Returns | ptr@eax the territory record where the Defense minister places its next defense (the needing territory of highest value above 0), or 0 when none |
| Reads | 0x4b4d60:the colony's territory list ring, first entry (entry + 0 territory, + 4 next entry; the address is used as a number, the loop end); 0x476914:i32 starting count of defenses (0 in the file, never written); 0x476918:i32 starting count of finished defenses (0); 0x47691c:i32 starting count of older defenses (0); 0x4b5234:i32 defense level by player number (-1, 0 or 1); 0x4b5718:u32 building counts by family, 15 x 32-bit (filled by 0x413a44 in the Defense orders step), indexed by family; 0x4b5754:u32 Defense minister's wanted building type (28 to 30); territory + 0x30 (i16 colonists), + 0x154 + 32 x square (ptr building of square 0 to 35), + 0x60e (i32 own defense buildings' strength), + 0x616 (i32 own units' strength), + 0x64c (i32 enemy ground and sea strength that can reach it), + 0x650 (i32 all enemy strength that can reach it); building + 0x4 (i8 type), + 0x5 (i8 family), + 0x14 (u16 labor left) |
| Writes | none (SendBuildingDemolish 0x44587e demolishes) |
| Random | none |
| Calls | 0x44587e SendBuildingDemolish |
| Called by | 0x417f4b DefenseMinisterScore; 0x417fd8 DefenseMinisterDefensePlace |
| Data | buildings.csv; computer_players.json#tables.personality_setup; computer_players.json#tables.not_tables |
| Tests |  |

## What it does

For each territory in the colony's list it works out own strength A, threat B and a value from colonists and buildings, counts its defenses (all, finished, of a type below the wanted one) and finds the weakest one; it demolishes that defense (command 22) when the finished count is above the personality's threshold d + 2, or above d while an older defense is there, and returns the territory of highest value (above 0) among those that need a defense by the thresholds a/b/c/d (spec F33.9). The value's adjustments (0 under 100 with a defense, x 4 / 3 + 75 when B is not 0, x 3 / 2 + 150 when B > A) are applied after each of the 36 squares, not once, so with B > A the value about doubles per square and wraps past 32 bits; the territories are then compared on the wrapped signed numbers.

## How it is used

Called twice per computer turn: by the Defense score step 0x417f4b (to add the defense's cost to its request) and by the orders step 0x417fd8 (to place it), each right after DefenseMinisterWantedBuildingType 0x417efa; both calls can demolish.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x34; push ebx; push esi; push edi ; 0x417c5c-0x417c64
ptr entry = 0x4b4d60     # first entry of the colony's territory list ring (entry + 0 territory, + 4 next entry) ; 0x417c65
ptr best_territory = 0     # returned; stays 0 when no territory needs a defense ; 0x417c6c-0x417c6e
i32 best_value = 0                                               ; 0x417c71-0x417c73
while entry != 0x4b4d60     # tested at the end of each pass; the first pass always runs ; 0x417c76
    ptr territory = u32[entry + 0x0]                             ; 0x417c76-0x417c7b
    i32 own_strength = i32[territory + 0x60e] + i32[territory + 0x616]     # A: own defense buildings' strength + own units' strength there; the sum wraps ; 0x417c7e-0x417c90
    i32 threat = i32[territory + 0x64c] + i32[territory + 0x650] / 4     # B: enemy ground and sea strength that can reach it + a quarter of all enemy strength that can reach it; the quarter rounds toward zero (adds 3 before the signed shift when negative) ; 0x417c93-0x417cb1
    i32 value = sx16(i16[territory + 0x30]) / 500     # colonists; signed, rounds toward zero ; 0x417cb4-0x417cc3
    i32 defense_count = i32[0x476914]     # all defenses on the squares so far; 0x476914 holds 0 in the file and nothing writes it ; 0x417cc5-0x417ccb
    i32 finished_defense_count = i32[0x476918]     # defenses with no labor left (+ 0x14 = 0); 0x476918 holds 0 ; 0x417cce-0x417cd4
    i32 older_defense_count = i32[0x47691c]     # defenses of a type below the wanted one; 0x47691c holds 0 ; 0x417cd7-0x417cdd
    i32 weakest_square = -1     # square of the defense of the lowest type, the first one among equals ; 0x417ce0
    i32 square = 0                                               ; 0x417ce3
    while square < 36 (signed)     # tested at the end of each pass; the first pass always runs ; 0x417ce5
        ptr building = u32[territory + 0x154 + square * 32]     # square record (territory + 0x140 + 32 x square) + 0x14: building pointer, 0 when the square is empty ; 0x417ce5-0x417ced
        if building != 0                                         ; 0x417cf4-0x417cf6
            i32 family = sx8(i8[building + 0x5])                 ; 0x417cfc
            switch family through index table 0x417d12 and jump table 0x417d21; above 14 (unsigned) takes the default     # cases from d.sh func ; 0x417d00-0x417d0b
            # table 0x417d12, 15 bytes (index)
            # table 0x417d21, 20 bytes (jump)
                case family 9 (City Center): value = value + 200 ; 0x417d35-0x417d3b
                case family 1, 2, 3 or 4 (farms, mines, power plants and Art Complex, factories): value = value + 100 ; 0x417d3d-0x417d40
                case family 14 (defenses): defense_count = defense_count + 1 ; 0x417d42
                    if u16[building + 0x14] == 0     # labor left 0: finished ; 0x417d45-0x417d4a
                        finished_defense_count = finished_defense_count + 1 ; 0x417d4c
                    end
                    if sx8(i8[building + 0x4]) < i32[0x4b5754] (signed)     # building type below the Defense minister's wanted building type (28 to 30) ; 0x417d4f-0x417d59
                        older_defense_count = older_defense_count + 1 ; 0x417d5b
                    end
                    if weakest_square == -1 or i8[u32[territory + 0x154 + weakest_square * 32] + 0x4] > i8[building + 0x4] (signed)     # the kept square's building type is higher than this one's ; 0x417d5e-0x417d78
                        weakest_square = square     # then on to the +50 test below ; 0x417d7a-0x417d7c
                    end
                case family 6 or 13 (culture buildings, housing): nothing     # their index entries jump straight to the +50 test at 0x417d81 ; 0x417d0b
                default (family 0, 5, 7, 8, 10, 11, 12, or above 14): value = value + 50 ; 0x417d7e
            end
            if u32[0x4b5718 + sx8(i8[building + 0x5]) * 4] == 1 and sx8(i8[building + 0x5]) != 14     # 0x4b5718 building counts by family (filled by the last Defense orders step): the player's only building of its family, defenses aside ; 0x417d81-0x417d96
                value = value + 50                               ; 0x417d98
            end
        end
        # the three steps below run after every square, empty or not, inside the square loop
        if defense_count != 0 and value < 100 (signed)           ; 0x417d9b-0x417da4
            value = 0                                            ; 0x417da6
        end
        if threat != 0                                           ; 0x417da8-0x417dac
            value = (value << 2) / 3 + 75     # the shift wraps; signed division, rounds toward zero ; 0x417dae-0x417dbe
        end
        if threat > own_strength (signed)                        ; 0x417dc0-0x417dc6
            value = (value * 3) / 2 + 150     # the product wraps (lea); sar 1 with the sign fix-up (jns, adc 0): rounds toward zero ; 0x417dc8-0x417dd7
        end
        square = square + 1                                      ; 0x417dd9
    end     # loop test square < 36 (signed)                     ; 0x417dda-0x417ddd
    i32 need = 0                                                 ; 0x417de3
    i32 defense_level = i32[0x4b5234 + argument 1 * 4]     # 0x4b5234 defense level by player number (-1, 0 or 1) ; 0x417de5-0x417de8
    if defense_level == -1     # Psycho Psusie ; 0x417def-0x417df2
        i32 threshold_a = 1; i32 threshold_b = 1; i32 threshold_c = 1; i32 threshold_d = 2 ; 0x417dfc-0x417e15
    else if defense_level == 0     # Senator Bob, William the Cool ; 0x417df4-0x417df5
        threshold_a = 1; threshold_b = 1; threshold_c = 1; threshold_d = 4 ; 0x417e17-0x417e30
    else if defense_level == 1     # Spyder the Spoiler, Techademus; no other level occurs: only the setups write 0x4b5234 (0 at 0x4115d9 and 0x4117cd, -1 at 0x411cb8, 1 at 0x411d05 and 0x411edb) and the reset 0x41214f clears it to 0 (0x4121a1), so a slot with no setup (type 0x7f, Bad Controller) has level 0 ; 0x417df7-0x417dfa
        threshold_a = 1; threshold_b = 2; threshold_c = 4; threshold_d = 4 ; 0x417e32-0x417e48
    end
    if threshold_d + 2 < finished_defense_count (signed) or (older_defense_count > 0 (signed) and finished_defense_count > threshold_d (signed)) ; 0x417e4b-0x417e62
        SendBuildingDemolish 0x44587e(territory, weakest_square, 0)     # command 22: the weakest defense, finished or not ; 0x417e64-0x417e6a
    end
    if defense_count < threshold_a or (defense_count < threshold_b and threat != 0) or (defense_count < threshold_c and own_strength / 2 < threat) or (defense_count < threshold_d and (own_strength * 3) / 4 < threat) or older_defense_count > 0     # all signed; the half uses sar 1 with the sign fix-up and the three quarters adds 3 before the shift when negative: both round toward zero; the product wraps ; 0x417e6f-0x417ebd
        need = 1                                                 ; 0x417ebf
    end
    if need != 0 and value > best_value (signed)                 ; 0x417ec4-0x417ecb
        best_value = value                                       ; 0x417ecd
        best_territory = territory                               ; 0x417ed0-0x417ed3
    end
    entry = u32[entry + 0x4]     # next entry of the ring        ; 0x417ed6-0x417edc
end     # loop test entry != 0x4b4d60                            ; 0x417edf-0x417ee7
return best_territory                                            ; 0x417eed
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4    ; 0x417ef0-0x417ef6
```
