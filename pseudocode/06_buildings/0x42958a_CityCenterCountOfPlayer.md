# 0x42958a CityCenterCountOfPlayer
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42958a |
| Name | CityCenterCountOfPlayer |
| Range | 0x42958a-0x4295cd 67 sha256:149c2b3cef37653536aca61320c60c1f03e37eb133d5f707c267b4cbe8963b50 |
| System | 6 |
| File | 06_buildings/0x42958a_CityCenterCountOfPlayer.md |
| Status | written |
| Build order | 0 |
| Tracker | 932 |
| Rules | Formulas 17 |
| Arguments | stdcall ret 4; player:i32@[ebp+8] (player number) |
| Returns | i32@eax the number of City Centers, finished or not, standing in territories the player owns (0 or more) |
| Reads | 0x521e3e-0x56545e building records (1,000 of 0x114 bytes), + 0x4 (i8 type), + 0x8 (i16 territory number); 0x4f243e:i8 territory owner (territory records 0x4f241e + 0x6ce x number, + 0x20); 0x56545e: end of the building records (the address is used as a number) |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x4290eb NewBuildingRecordFill; 0x4295cd PriceOfBuildingType |
| Data | none |
| Tests | T3-0x42958a-01 |

## What it does

Counts the building records of type 33 (City Center), finished or still construction sites, whose territory is owned by the player; it walks all 1,000 records, free ones having type 0.

## How it is used

A City Center counts for whoever owns its territory now, so captured City Centers count for the captor. The placement 0x4290eb stores this count - 1, taken after the new record's type and territory are written, as the new City Center's number (+ 0xc).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                           ; 0x42958a-0x42958d
i32 player = argument 1                                          ; 0x42958e
i32 count = 0                                                    ; 0x429591
ptr building = 0x521e3e     # first of the 1,000 building records of 0x114 bytes ; 0x429593
while building < 0x56545e (unsigned)     # end of the building records; the test sits at the loop end, reached first by a jump ; 0x429598, 0x4295bf-0x4295c4
    if sx8(i8[building + 0x4]) == 33     # type City Center  ; 0x42959a-0x4295a1
        i32 owner = sx8(i8[0x4f243e + sx16(i16[building + 0x8]) * 0x6ce])     # owner (+ 0x20) of the building's territory; index x 0x367 x 2 ; 0x4295a3-0x4295ad
        if player == owner, count = count + 1                    ; 0x4295b5-0x4295b9
    end
    building = building + 0x114                                  ; 0x4295ba
end
return count                                                     ; 0x4295c6
frame pop ebx; pop ebp; ret 4                                    ; 0x4295c8-0x4295ca
```
