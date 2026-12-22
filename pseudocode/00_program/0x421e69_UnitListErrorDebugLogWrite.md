# 0x421e69 UnitListErrorDebugLogWrite
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x421e69 |
| Name | UnitListErrorDebugLogWrite |
| Range | 0x421e69-0x421f23 186 sha256:79bf6365189834e491a74226d2c99b989b8f24309cd4e4c68b0f4ec0777559cd |
| System | 0 |
| File | 00_program/0x421e69_UnitListErrorDebugLogWrite.md |
| Status | written |
| Build order | 2 |
| Tracker | 754 |
| Rules |  |
| Arguments | stdcall ret 0xc; message:ptr@[ebp+8] (text of the error); unit:ptr@[ebp+0xc] (map unit record, or 0 when there is none); list_kind:i32@[ebp+0x10] (0 No, 1 Free, 2 Invader, 3 Defender; no range test) |
| Returns | i32@eax 0 always; no caller reads it |
| Reads | 0x477960-0x477970:ptr 4 list kind names ("No", "Free", "Invader", "Defender"); unit +0x40:ptr came-from territory record (its name is at + 0x0); unit +0xb:text name; 0x56545e:unit records, 560 of 0x5c bytes (the address is used as a number) |
| Writes | none (its local text of 256 bytes; two entries of DEBUG.TXT through 0x430287) |
| Random | none |
| Calls | 0x465a85; 0x421e68 UnitListErrorDoNothing; 0x430287 DebugLogMessageWrite |
| Called by | 0x421f23 UnitListValidateOne; 0x422029 UnitListValidateAll |
| Data | strings.json#tables.code_literals; strings.json#tables.pointer_tables |
| Tests |  |

## What it does

Reports a unit list error in DEBUG.TXT as two entries (0x430287): first 'Army list validation error', then a text of several lines with the message and the list kind. For a unit record the text adds its number, its name and, as 'Home Terr', the name of its came-from territory ('No home' when it has none); without a record it says 'pArmy = NULL'.

## How it is used

0x421f23 calls it for each fault it finds in a list, and 0x422029 with kind 0 ('No List') for each unit record that is on no list.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x110; push ebx; push esi; push edi     # locals: text (256 bytes at [ebp-0x110]), kind_names (4 addresses at [ebp-0x10]) ; 0x421e69-0x421e74
i32 list_kind = argument 3     # 0 No, 1 Free, 2 Invader, 3 Defender ; 0x421e75
ptr unit = argument 2     # unit record, or 0                ; 0x421e78
ptr message = argument 1                                     ; 0x421e7b
copy 16 bytes from 0x477960 to kind_names     # rep movsd of 4 text addresses: "No", "Free", "Invader", "Defender"; esi and edi are saved round the copy ; 0x421e7e-0x421e90
if unit == 0                                                 ; 0x421e91-0x421e93
    wsprintfA 0x465a85(text, 0x477a7d "%s\n%s List\npArmy = NULL", message, u32[kind_names + list_kind * 4])     # cdecl, the caller removes 16 bytes ; 0x421e95-0x421eae
else
    if u32[unit + 0x40] != 0     # the unit's came-from territory record ; 0x421eb0-0x421eb4
        ptr territory_name = u32[unit + 0x40]     # the name is the record's first field (+ 0x0), so the record's address serves as the text ; 0x421eb6-0x421eb9
    else
        ptr territory_name = 0x477ad4 "No home"                  ; 0x421ebb
    end
    ptr unit_name = unit + 0xb     # the code takes 0x477acc "No name" instead when unit + 0xb is 0, which never happens for a unit record ; 0x421ec1-0x421ecd
    i32 unit_number = (unit - 0x56545e) / 0x5c     # cdq, then idiv signed, rounds toward zero, the quotient kept: the record's number among the 560 unit records ; 0x421ed3-0x421ee1
    wsprintfA 0x465a85(text, 0x477a95 "%s\n%s List\nArmy Index: %d\nArmy Name: %s\nHome Terr: %s\n", message, u32[kind_names + list_kind * 4], unit_number, unit_name, territory_name)     # cdecl, the caller removes 28 bytes ; 0x421ec0, 0x421ed2, 0x421ee3-0x421efa
    UnitListErrorDoNothing 0x421e68()                        ; 0x421efd
end
DebugLogMessageWrite 0x430287(0x477adc "Army list validation error")     # an entry of DEBUG.TXT ; 0x421f02-0x421f07
DebugLogMessageWrite 0x430287(text)                          ; 0x421f0c-0x421f13
return 0                                                     ; 0x421f18
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0xc ; 0x421f1a-0x421f20
```
