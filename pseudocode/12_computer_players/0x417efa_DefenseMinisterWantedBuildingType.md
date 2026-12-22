# 0x417efa DefenseMinisterWantedBuildingType
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x417efa |
| Name | DefenseMinisterWantedBuildingType |
| Range | 0x417efa-0x417f4b 81 sha256:7eb08ef3cc4cb9060c9bc966ff3c4315b4f7af82b892cc96046185582da8c1bf |
| System | 12 |
| File | 12_computer_players/0x417efa_DefenseMinisterWantedBuildingType.md |
| Status | written |
| Build order | 0 |
| Tracker | 572 |
| Rules | F33.9 |
| Arguments | stdcall ret 4; player:i32@[ebp+8] (player number) |
| Returns | none (eax is left as the type chosen; no caller reads it) |
| Reads | 0x4979c9:i8 building table byte 37 technology needed (0x4979a4 + 40 x type, types 28 to 30); 0x498be4:i16 technology table + 0 known-by-player bits (40-byte records) |
| Writes | 0x4b5754:u32 Defense minister's wanted building type |
| Random | none |
| Calls | none |
| Called by | 0x417f4b DefenseMinisterScore; 0x417fd8 DefenseMinisterDefensePlace |
| Data | buildings.csv; technologies.csv |
| Tests |  |

## What it does

Sets the Defense minister's wanted building type (0x4b5754) to the first of Anti Matter Defense (30), Energy Defense (29) and Laser Defense (28) whose needed technology is none or known by the player (F33.9). Laser Defense needs none, so 28 is the result when neither of the others is known.

## How it is used

Called by the Defense score 0x417f4b and by 0x417fd8 (Defense orders), each before the territory choice 0x417c5c reads the type.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi             ; 0x417efa-0x417efe
i32 player = argument 1                                      ; 0x417eff
u32[0x4b5754] = 28     # Defense wanted building type = Laser Defense ; 0x417f02
i32 type = 30     # Anti Matter Defense first                ; 0x417f0c
while type >= 28 (signed)     # tested at the end of each pass; the first pass always runs ; 0x417f40-0x417f43
    i32 technology = sx8(i8[0x4979c9 + type * 40])     # building table byte 37 technology needed ; 0x417f11-0x417f14
    if technology == 0 or ((1 << player) & sx16(i16[0x498be4 + technology * 40])) != 0     # none needed, or known by the player ; 0x417f1c-0x417f36
        u32[0x4b5754] = type                                 ; 0x417f38
        go to done     # leaves the loop                     ; 0x417f3d
    end
    type = type - 1                                          ; 0x417f3f
end
done: frame pop esi; pop ebx; pop ebp; ret 4     # eax holds type, which no caller reads ; 0x417f45-0x417f48
```
