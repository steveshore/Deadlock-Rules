# 0x414949 ComputerPlayerColonistsToSmallTerritoriesMove
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x414949 |
| Name | ComputerPlayerColonistsToSmallTerritoriesMove |
| Range | 0x414949-0x4149dd 148 sha256:1c852dbeb06400d46e012772965c625dae3fa5eb1b82ce219a0d2b4686303adf |
| System | 12 |
| File | 12_computer_players/0x414949_ComputerPlayerColonistsToSmallTerritoriesMove.md |
| Status | written |
| Build order | 24 |
| Tracker | 514 |
| Rules | F33.16 |
| Arguments | stdcall ret 4; list:ptr@[ebp+8] (first entry of the colony's territory list ring, 0x4b4d60 at every call site) |
| Returns | none (eax is left as the last call or instruction left it) |
| Reads | 0x4b51c4:i32 the colony's budget pool, credits (first of 11 32-bit numbers, 0x4b51c4-0x4b51f0); list entry + 0x0 (ptr territory), + 0x4 (ptr next entry); territory + 0x30 (i16 colonists) |
| Writes | 0x4b51c4:i32 the colony's budget pool, credits (4 taken for each move) |
| Random | none |
| Calls | 0x445dd5 SendMoveColonistsBetweenTerritories; 0x428d9a FinishedBuildingOfFamilyFind |
| Called by | 0x411652 SenatorBobTurn; 0x411957 WilliamTheCoolTurn; 0x411b81 PsychoPsusieTurn; 0x411d33 SpyderTheSpoilerTurn; 0x411f14 TechademusTurn |
| Data | none |
| Tests |  |

## What it does

Picks as source the list territory with the most colonists, if it has at least 300 (the first of equals); then for each territory in list order that has a finished housing (family 13), moves 100 colonists from the source (SendMoveColonistsBetweenTerritories 0x445dd5, command 30) while (it has under 100 and the source over 300) or (it has under 500 and the source over 4000), and the pool holds at least 4 credits; each move takes 4 from the pool, and a refused move goes on to the next territory. The housing check and the counts are read again before every move.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx; push ebx; push esi; push edi ; 0x414949-0x41494f
ptr entry = argument 1     # list: first entry of the colony's territory list ring (0x4b4d60 at every call site) ; 0x414950
ptr source = 0     # the territory the colonists leave           ; 0x414953
ptr first_entry = entry     # kept in the local at [ebp-4]       ; 0x414955
i32 most_colonists = 0                                           ; 0x414958
# Pass 1: the source is the territory with the most colonists, if it has at least 300 (strictly more than the best so far, so the first of equals wins)
while entry != first_entry     # tested at the end of each pass; the first pass always runs ; 0x41495a
    ptr territory = u32[entry + 0x0]                             ; 0x41495a
    if i16[territory + 0x30] >= 300 (signed)     # colonists     ; 0x41495c-0x414962
        if most_colonists < sx16(i16[territory + 0x30]) (signed) ; 0x414964-0x41496a
            most_colonists = sx16(i16[territory + 0x30])         ; 0x41496c
            source = territory                                   ; 0x414970
        end
    end
    entry = u32[entry + 0x4]     # next entry of the ring        ; 0x414972
end     # loop test entry != first_entry                         ; 0x414975-0x414978
if source == 0, return     # no territory has 300 colonists; jumps to the frame exit ; 0x41497a-0x41497c
# Pass 2: entry is back at first_entry; each territory with a finished housing receives 100 colonists at a time
while entry != first_entry     # tested at the end of each pass; the first pass always runs ; 0x41497e
    ptr destination = u32[entry + 0x0]                           ; 0x41497e
    # the test below runs first (the jump at 0x414980 enters at it) and again after every move; colonist counts are 16-bit signed and read again each time
    while FinishedBuildingOfFamilyFind 0x428d9a(destination, 13, 0) != -1 and ((i16[destination + 0x30] < 100 and i16[source + 0x30] > 300) or (i16[destination + 0x30] < 500 and i16[source + 0x30] > 4000)) and i32[0x4b51c4] >= 4 (signed)     # family 13 housing; 0x4b51c4 the colony's budget pool, credits ; 0x414980, 0x414998-0x4149cb
        if SendMoveColonistsBetweenTerritories 0x445dd5(source, destination, 100, 0) == 0, break     # command 30; refused: on to the next territory ; 0x414982-0x41498f
        i32[0x4b51c4] = i32[0x4b51c4] - 4     # the move takes 4 credits from the pool ; 0x414991
    end
    entry = u32[entry + 0x4]     # next entry of the ring        ; 0x4149cd
end     # loop test entry != first_entry                         ; 0x4149d0-0x4149d3
frame pop edi; pop esi; pop ebx; pop ecx; pop ebp; ret 4         ; 0x4149d5-0x4149da
```
