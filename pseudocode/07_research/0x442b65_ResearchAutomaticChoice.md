# 0x442b65 ResearchAutomaticChoice
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x442b65 |
| Name | ResearchAutomaticChoice |
| Range | 0x442b65-0x442bbd 88 sha256:af860ffbcfbbbf8661c40657cd8a0ad6e7f14f28128cb89b821e9aef14dffa45 |
| System | 7 |
| File | 07_research/0x442b65_ResearchAutomaticChoice.md |
| Status | written |
| Build order | 24 |
| Tracker | 1423;195 |
| Rules | F24.2 |
| Arguments | cdecl; none |
| Returns | none |
| Reads | 0x47fa78:ptr local player record, + 0x3a (i8 technology being researched, 0 for none); 0x4dd920:i32 local player; 0x498be4:i16 technology table + 0 known-by-player bits (40-byte records, indexed by the technology being researched) |
| Writes | none |
| Random | none |
| Calls | 0x442b34 ResearchBuildingPaidAndSwitchedOnExists; 0x44ddb9 ResearchAutomaticPick; 0x445e48 SendResearchChoice |
| Called by | 0x442dd1 MainRoutineAndTurnLoop |
| Data | technologies.csv |
| Tests |  |

## What it does

Start-of-turn step 0.6 (F24.2): when the local player's current research (player + 0x3a) is already known to it, picks the next technology (0x44ddb9) and sends it with 0x445e48. When nothing is being researched (technology 0), it goes on only if a lab with all its materials is switched on anywhere (0x442b34), and then picks only when the empty slot 0 is marked known for the local player.

## How it is used

Called once per turn by the turn loop 0x442dd1 at 0x443229, on each human player's own machine for the local player only.

## Pseudocode

```
frame push ebp; mov ebp, esp                                               ; 0x442b65-0x442b66
ptr player = u32[0x47fa78] local_player_record                             ; 0x442b68
if u8[player + 0x3a] != 0 or ResearchBuildingPaidAndSwitchedOnExists 0x442b34() != 0     # something is being researched, or nothing is and a lab with all its materials is switched on anywhere; the lab search runs only when nothing is being researched  ; 0x442b6d-0x442b7a
    i32 local_player = u32[0x4dd920] local_player                          ; 0x442b7c
    i32 player_bit = 1 << (local_player & 31)                              ; 0x442b82-0x442b87
    i32 research = sx8(i8[u32[0x47fa78] + 0x3a])     # technology being researched, 0 for none  ; 0x442b89-0x442b8f
    if player_bit & sx16(i16[0x498be4 + research * 40]) != 0     # technology table + 0 known-by-player bits: the current research is already known (for 0, the empty slot was marked learned, F23.5)  ; 0x442b93-0x442ba0
        i32 pick = ResearchAutomaticPick 0x44ddb9(u32[0x47fa78], 0)        ; 0x442ba2-0x442baa
        call 0x445e48(u32[0x4dd920], pick)     # sends the choice as command 32 and stores it  ; 0x442baf-0x442bb6
    end
end
frame pop ebp; ret                                                         ; 0x442bbb-0x442bbc
```
