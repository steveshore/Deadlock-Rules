# 0x450fc8 TechnologyToStealPick
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x450fc8 |
| Name | TechnologyToStealPick |
| Range | 0x450fc8-0x451025 93 sha256:3d79f9593b1df420791f853a0e55c0995538bf0f9e0745be544d25b513987139 |
| System | 10 |
| File | 10_missions_events/0x450fc8_TechnologyToStealPick.md |
| Status | written |
| Build order | 2 |
| Tracker | 1796 |
| Rules | F27.6 |
| Arguments | stdcall ret 8; thief_player:i32@[ebp+8] (colony that gains the technology); victim_player:i32@[ebp+0xc] (colony that knows it) |
| Returns | i32@eax the first technology number (0 to 35) in the walk that the victim knows and the thief does not, or 0 when there is none; technology 0 found returns 0 too, which callers read as none |
| Reads | 0x498be4:i16 technology table + 0 known-by-player bits (40-byte records, 36 technologies) |
| Writes | none |
| Random | second generator x1 @0x450fe9 |
| Calls | 0x440678 RandomBelowLimit |
| Called by | 0x4401ae RiotsAndDefectionsInTerritory; 0x451365 MissionPassResultsApply |
| Data | technologies.csv |
| Tests | T3-0x450fc8-01 |

## What it does

Starts at a random technology number 0 to 35 and walks forward, wrapping from 35 to 0, to the first technology whose known-by bits hold the victim's bit and not the thief's; returns its number, or 0 after a full round with none.

## How it is used

Draw order: one draw of its own, RandomBelowLimit(36, 'Steal Tech') at 0x450fe9 for the starting technology; it calls no other drawing routine. Used by Steal Technology after its 20% roll (0x4518f5, thief = the unit's colony, victim = the territory owner) and by the defections 0x440281 (thief = the receiving territory's owner, victim = the defecting territory's owner).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x450fc8-0x450fcd
u32 victim_bit = 1 << argument 2     # the victim's player bit (shift count is the low 5 bits) ; 0x450fce-0x450fd6
u32 thief_bit = 1 << argument 1     # the thief's player bit    ; 0x450fd8-0x450fe0
i32 start = RandomBelowLimit 0x440678(36, "Steal Tech")     # 0 to 35 ; 0x450fe2-0x450fee
i32 technology = start                                           ; 0x450ff0
while start != technology     # tested at the end of each pass; the first pass always runs ; 0x451018-0x45101a
{
    if sx16(i16[0x498be4 + technology * 40]) & victim_bit != 0     # technology table + 0 known-by bits: the victim knows it ; 0x450ff2-0x450fff
        if sx16(i16[0x498be4 + technology * 40]) & thief_bit == 0, return technology     # the thief does not know it; jumps to the frame exit ; 0x451001-0x45100e
    end
    technology = technology + 1                                  ; 0x451010
    if technology >= 36 (signed), technology = 0     # wraps round ; 0x451011-0x451016
}
return 0     # none found                                        ; 0x45101c
frame pop edi; pop esi; pop ebx; pop ebp; ret 8                  ; 0x45101e-0x451022
```
