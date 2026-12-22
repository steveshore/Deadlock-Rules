# 0x421f23 UnitListValidateOne
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x421f23 |
| Name | UnitListValidateOne |
| Range | 0x421f23-0x422029 262 sha256:d6f34b002206f91e81b92a9af83d59a99219432c65ba5231bb9df6a5a9db2d7b |
| System | 0 |
| File | 00_program/0x421f23_UnitListValidateOne.md |
| Status | written |
| Build order | 3 |
| Tracker | 755 |
| Rules |  |
| Arguments | stdcall ret 0xc; list_head:ptr@[ebp+8] (first unit record of the list, 0 for an empty list); marks:ptr@[ebp+0xc] (560 16-bit values, one per unit record, 0 = not met yet); list_kind:i32@[ebp+0x10] (1 Free, 2 Invader, 3 Defender; passed on to the report) |
| Returns | none |
| Reads | 0x56545e:unit records, 560 of 0x5c bytes, to 0x571d9e (the address is used as a number); 0x571d9e:end of the unit records (the address is used as a number); unit +0x54:ptr next; unit +0x58:ptr previous; the mark table (argument 2) |
| Writes | the mark table (argument 2): each unit's place in its list, 1 for the first |
| Random | none |
| Calls | 0x421e69 UnitListErrorDebugLogWrite |
| Called by | 0x422029 UnitListValidateAll |
| Data | strings.json#tables.code_literals |
| Tests |  |

## What it does

Checks one unit list. It walks the next links (+ 0x54) and marks each record with its place 1, 2, 3 and so on, then walks back along the previous links (+ 0x58) from the last record and checks that the marks count down. It reports through 0x421e69 a head outside the unit records (the list is then skipped), a next or previous link outside them, a record already marked (its first mark is kept) and a mark that does not match.

## How it is used

UnitListValidateAll 0x422029 runs it on the free list and on both unit lists of each of the 112 territories with one mark table, and then uses the table to find the records on no list.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi   ; 0x421f23-0x421f28
ptr marks = argument 2     # 560 16-bit values, one per unit record ; 0x421f29
ptr list_head = argument 1                                   ; 0x421f2c
ptr last_unit = 0                                            ; 0x421f2f
u16 position = 1                                             ; 0x421f31
u16 last_position = 1                                        ; 0x421f35
if list_head != 0 and (list_head < 0x56545e (unsigned) or list_head >= 0x571d9e (unsigned))     # outside the 560 unit records ; 0x421f39-0x421f4b
    UnitListErrorDebugLogWrite 0x421e69(0x477af7 "Started with an invalid army list head.", 0, argument 3)     # argument 3: the list kind ; 0x421f4d-0x421f57
    return     # jumps to the frame exit                     ; 0x421f5c
end
ptr unit = list_head                                         ; 0x421f61
while unit != 0     # forward along the next links; tested before the first pass and at the end of each pass ; 0x421f63-0x421f65, 0x421fc2-0x421fc4
    if u32[unit + 0x54] != 0 and (u32[unit + 0x54] < 0x56545e (unsigned) or u32[unit + 0x54] >= 0x571d9e (unsigned))     # next unit outside the unit records ; 0x421f67-0x421f7f
        UnitListErrorDebugLogWrite 0x421e69(0x477b1f "Found an invalid nextArmy.", unit, argument 3)     # the walk goes on into the bad link all the same ; 0x421f81-0x421f8a
    end
    i32 unit_number = (unit - 0x56545e) / 0x5c     # cdq, then idiv signed, rounds toward zero, the quotient kept; no range test ; 0x421f8f-0x421f9d
    if u16[marks + unit_number * 2] != 0     # already met in this list or an earlier one ; 0x421f9f-0x421fa4
        UnitListErrorDebugLogWrite 0x421e69(0x477b3a "Found an army that is on two lists.", unit, argument 3)     # its first mark is kept ; 0x421fa6-0x421fb4
    else
        u16[marks + unit_number * 2] = position              ; 0x421fb6
    end
    last_unit = unit                                         ; 0x421fba
    last_position = position                                 ; 0x421fbc
    unit = u32[unit + 0x54]     # next unit; a list that loops back on itself never ends ; 0x421fbe
    position = position + 1     # only the low 16 bits are used ; 0x421fc1
end
unit = last_unit     # 0 for an empty list: the second walk is skipped ; 0x421fc6
position = last_position                                     ; 0x421fc8
while unit != 0     # back along the previous links; tested before the first pass and at the end of each pass ; 0x421fca-0x421fcc, 0x42201e-0x422020
    if u32[unit + 0x58] != 0 and (u32[unit + 0x58] < 0x56545e (unsigned) or u32[unit + 0x58] >= 0x571d9e (unsigned))     # previous unit outside the unit records ; 0x421fce-0x421fe6
        UnitListErrorDebugLogWrite 0x421e69(0x477b5e "Found an invalid prevArmy.", unit, argument 3) ; 0x421fe8-0x421ff1
    end
    i32 unit_number = (unit - 0x56545e) / 0x5c     # as above ; 0x421ff6-0x422004
    if position != u16[marks + unit_number * 2]     # 16-bit compare ; 0x422006-0x42200a
        UnitListErrorDebugLogWrite 0x421e69(0x477b79 "prevArmy and nextArmy links don't correspond.", unit, argument 3) ; 0x42200c-0x422015
    end
    unit = u32[unit + 0x58]     # previous unit              ; 0x42201a
    position = position - 1                                  ; 0x42201d
end
frame pop edi; pop esi; pop ebx; pop ebp; ret 0xc            ; 0x422022-0x422026
```
