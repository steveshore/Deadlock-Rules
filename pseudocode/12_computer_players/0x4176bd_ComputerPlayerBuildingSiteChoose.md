# 0x4176bd ComputerPlayerBuildingSiteChoose
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4176bd |
| Name | ComputerPlayerBuildingSiteChoose |
| Range | 0x4176bd-0x417774 183 sha256:27d00282358104c7eb43da7a8c24dea66cd24fe8b9f88de475ed484ac9546dba |
| System | 12 |
| File | 12_computer_players/0x4176bd_ComputerPlayerBuildingSiteChoose.md |
| Status | written |
| Build order | 3 |
| Tracker | 567 |
| Rules | F33.10; F33.16 |
| Arguments | stdcall ret 0x14; type:i32@[ebp+8] (building type); purpose:i32@[ebp+0xc] (passed to ComputerPlayerBuildingSiteScore 0x412f75); list:ptr@[ebp+0x10] (first entry of the territory list ring; every caller passes 0x4b4d60); square_out:ptr@[ebp+0x14] (32-bit number that receives the chosen square); continent:i32@[ebp+0x18] (continent number 0 to 31, or -1 for any) |
| Returns | ptr@eax the chosen territory record, or 0 when no listed territory scored above -10,000 on the continent |
| Reads | 0x4979ab:i8 building table byte 7 family (40-byte records from 0x4979a4); list entries: + 0 (ptr territory), + 4 (ptr next entry); territory+0x22:i8 continent number; territory+0x5d0:u32 neighbor continents mask (bit per continent); territory+0x5d4:u32 across-sea continents mask (bit per continent) |
| Writes | square_out (argument 4):u32 the chosen territory's best square (left as it was when no territory is chosen) |
| Random | none |
| Calls | 0x428d62 BuildingOfFamilyFind; 0x412f75 ComputerPlayerBuildingSiteScore |
| Called by | 0x416039 ComputerPlayerBuildUpBuildingStart; 0x417800 ComputerPlayerOpeningScriptRun; 0x41b376 WarMinisterWantedBuildingChoose |
| Data | buildings.csv |
| Tests | T3-0x4176bd-01 |

## What it does

Picks the site for a new building of a computer player (spec F33.16 .366860, F33.10): among the listed territories that hold Housing, the one with the highest score from 0x412f75 (the first on a tie), with its best square; a continent other than -1 limits it to territories on that continent, or for a Shipyard or Hydroport (family 7) to territories with that continent in their neighbor or across-sea mask. It returns 0 when no score is above -10,000.

## How it is used

The build-up script 0x416039 and the opening script runner 0x417800 pass continent -1; War's wish 0x41b376 passes the continent it is working on, or -1 for the whole colony.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x10; push ebx; push esi; push edi ; 0x4176bd-0x4176c5
ptr entry = argument 3     # first entry of the territory list ring (+ 0 territory, + 4 next entry) (ebx) ; 0x4176c6
ptr first_entry = entry     # local_0x4                          ; 0x4176c9
ptr best_territory = 0     # local_0x8                           ; 0x4176cc-0x4176ce
i32 best_score = -10000     # edi                                ; 0x4176d1
while entry != first_entry     # tested at the end of each pass; the first pass always runs ; 0x417753-0x417756
    ptr territory = u32[entry + 0]     # esi                     ; 0x4176d6
    if BuildingOfFamilyFind 0x428d62(territory, 13, 0) != -1     # the territory holds Housing (family 13), finished or not ; 0x4176d8-0x4176e3
        i32 score = ComputerPlayerBuildingSiteScore 0x412f75(territory, argument 1, argument 2, address of local_0xc, address of local_0x10)     # type, purpose; local_0xc receives the best square, local_0x10 the site value (not used) ; 0x4176e5-0x4176f4
        if best_score < score (signed)     # a tie keeps the earlier territory ; 0x4176f9-0x4176fb
            if argument 5 == -1 or sx8(i8[territory + 0x22]) == argument 5 or (sx8(i8[0x4979ab + argument 1 * 40]) == 7 and (((1 << (argument 5 & 31)) & u32[territory + 0x5d0]) != 0 or ((1 << (argument 5 & 31)) & u32[territory + 0x5d4]) != 0))     # any continent, or the territory's continent, or a family 7 building (Shipyard, Hydroport) whose territory has the continent in its neighbor or across-sea mask ; 0x4176fd-0x417741
                best_score = score                               ; 0x417743
                u32[argument 4] = i32 local_0xc     # square_out receives the territory's best square ; 0x417745-0x41774b
                best_territory = territory                       ; 0x41774d
            end
        end
    end
    entry = u32[entry + 4]     # next entry                      ; 0x417750
end
if best_score > -10000 (signed)                                  ; 0x41775c-0x417762
    return best_territory                                        ; 0x417768
else
    return 0     # no site                                       ; 0x417764-0x417766
end
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0x14 ; 0x41776b-0x417771
```
