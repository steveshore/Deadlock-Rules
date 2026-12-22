# 0x44e07e WorldTerritoryNameChoose
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44e07e |
| Name | WorldTerritoryNameChoose |
| Range | 0x44e07e-0x44e12d 175 sha256:a121ec00b8e66db4e2ba302d04ee3909571f45d33a48c25f6bdbb3981f701bd3 |
| System | 1 |
| File | 01_setup_world/0x44e07e_WorldTerritoryNameChoose.md |
| Status | written |
| Build order | 1 |
| Tracker | 1722 |
| Rules | F18.2 |
| Arguments | stdcall ret 4; territory:ptr@[ebp+8] (territory record; its terrain at + 0x21 is already set) |
| Returns | none (eax is left holding a work value) |
| Reads | territory + 0x21 (i8 terrain 0 to 4); 0x499e5c:u16 territory name counter per terrain (5 values, indexed by terrain); 0x49bbee:i16 territory name header + 0 count of names of the terrain (5 entries of 6 bytes, indexed by terrain; 252 each); 0x49bbf0:u32 territory name header + 2 pointer to the terrain's name list; name entries in 0x499e66-0x49bbee (6 bytes each: + 0 u16 used, + 2 u32 string pointer); 0x4a1084:u32 terrain name pointers (5: Sea, Plains, Forest, Swamp, Mountains) |
| Writes | 0x499e5c:u16 territory name counter of the terrain (+ 1); territory + 0 (name text: the list name, 24 bytes with the rest filled with 0, or the text "<terrain> #n" with its ending zero byte); 0x499e66-0x49bbee:u16 used mark of the picked name entry (set to 1 when the list name is taken) |
| Random | second generator x1 @0x44e0a5 |
| Calls | 0x4636fc SecondGeneratorNext; 0x461e8c; 0x45f4c4 |
| Called by | 0x43c170 WorldTerritoryRecordsBuild |
| Data | strings.json#tables.territory_names; strings.json#tables.string_pointers; strings.json#tables.code_literals |
| Tests | T3-0x44e07e-01 |

## What it does

Names a territory (spec F18.2 .448687): adds 1 to its terrain's counter, picks entry (draw mod the list's count, 252) of its terrain's name list and, when that entry is not used, copies its name into the record (at most 24 bytes) and marks it used; when it is used, the name is "<terrain> #n" (format 0x4a0094) with n the counter, so the ordinal of this territory among the territories of its terrain named so far. One draw at most (0x44e0a5), none when the list's count is 0; no second pick.

## How it is used

Called by the territory records step 0x43c170 (0x43c221) once per territory, after 0x44e038 has cleared the marks and counters and before the block list (0x438b94).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x80; push ebx; push esi; push edi ; 0x44e07e-0x44e086
ptr territory = argument 1     # territory record; its name is the text at + 0 ; 0x44e087
i32 terrain = sx8(i8[territory + 0x21])     # 0 Sea, 1 Plains, 2 Forest, 3 Swamp, 4 Mountains ; 0x44e08a
u16[0x499e5c + terrain * 2] = trunc16(u16[0x499e5c + terrain * 2] + 1)     # territory name counter of the terrain, counted before the pick ; 0x44e08e
i32 name_count = sx16(i16[0x49bbee + terrain * 6])     # territory name header: count of names of the terrain (252) ; 0x44e096-0x44e099
if name_count != 0                                               ; 0x44e0a1-0x44e0a3
{
    u32 name_draw = SecondGeneratorNext 0x4636fc()     # the one draw ; 0x44e0a5
    i32 pick = name_draw % name_count     # idiv: signed remainder kept, takes the sign of the dividend; 0 to name_count - 1; then jumps past the else ; 0x44e0aa-0x44e0af
}
else
{
    pick = 0     # no draw                                   ; 0x44e0b1
}
ptr entry = u32[0x49bbf0 + terrain * 6] + pick * 6     # the terrain's name list (header + 2), entries of 6 bytes {u16 used, u32 string} ; 0x44e0b3-0x44e0c2
if u16[entry] != 0     # the picked name is already used: no second pick ; 0x44e0c4-0x44e0c8
{
    # name_text: a local text of 0x80 bytes at [ebp - 0x80]
    call 0x461e8c(name_text, 0x4a0094 "%s #%d", u32[0x4a1084 + terrain * 4], sx16(i16[0x499e5c + terrain * 2]))     # sprintf: terrain name and the counter, for example "Plains #7"; cdecl ; 0x44e0ca-0x44e0e8
    copy name_text with its ending zero byte to territory + 0     # inline strcpy (repne scasb, rep movsd, rep movsb; edi saved and restored around it); no length limit; then jumps to the frame exit ; 0x44e0eb-0x44e10f
}
else
{
    call 0x45f4c4(territory, u32[entry + 2], 0x18)     # strncpy: copy the name text, at most 24 bytes, the rest of the 24 filled with 0; cdecl ; 0x44e111-0x44e11c
    u16[entry] = 1     # the name entry is marked used ; 0x44e11f
}
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4    ; 0x44e124-0x44e12a
```
