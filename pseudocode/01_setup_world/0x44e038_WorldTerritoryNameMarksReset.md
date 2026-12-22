# 0x44e038 WorldTerritoryNameMarksReset
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44e038 |
| Name | WorldTerritoryNameMarksReset |
| Range | 0x44e038-0x44e07e 70 sha256:3461a6bf02c0397d14131b317303cbe71710150bf8ec953cd69fd87f016c69f2 |
| System | 1 |
| File | 01_setup_world/0x44e038_WorldTerritoryNameMarksReset.md |
| Status | written |
| Build order | 0 |
| Tracker | 1721 |
| Rules |  + F18.2 |
| Arguments | cdecl; none |
| Returns | none |
| Reads | 0x49bbee-0x49bc0c:territory name header, 5 entries of 6 bytes, one per terrain: +0 i16 count of names (252), +2 u32 pointer to the terrain's name list |
| Writes | 0x499e66-0x49bbee:u16 used mark of every territory name entry (entries of 6 bytes {u16 used, u32 string}, reached through the header's list pointers); 0x499e5c-0x499e66:u16 territory name counter per terrain (5 values, set to 0 by memset 0x45f34c) |
| Random | none |
| Calls | 0x45f34c |
| Called by | 0x43c170 WorldTerritoryRecordsBuild |
| Data | strings.json#tables.territory_names |
| Tests |  |

## What it does

Clears the used mark of every entry of the five territory name lists (one per terrain) and sets the five per-terrain name counters at 0x499e5c to 0, so the naming of the territories that follows starts fresh.

## How it is used

Called by the territory records step 0x43c170 once, before its loop names each territory with 0x44e07e.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi       ; 0x44e038-0x44e03c
ptr header = 0x49bbee     # territory name header: 5 entries of 6 bytes {i16 count, u32 list} ; 0x44e03d
i32 terrain = 0                                              ; 0x44e042
while terrain < 5 (signed)     # tested at the end of each pass; the first pass always runs ; 0x44e063-0x44e067
{
    ptr entry = u32[header + terrain * 6 + 2]     # the terrain's name list: entries of 6 bytes {u16 used, u32 string} ; 0x44e044-0x44e047
    i32 index = 0                                            ; 0x44e04b
    while index < sx16(i16[header + terrain * 6]) (signed)     # names in the list (252); the jump goes to this test first ; 0x44e04d, 0x44e058-0x44e061
    {
        u16[entry] = 0     # the name is free again          ; 0x44e04f
        index = index + 1                                    ; 0x44e054
        entry = entry + 6                                    ; 0x44e055
    }
    terrain = terrain + 1                                    ; 0x44e063
}
call 0x45f34c(0x499e5c, 0, 10)     # memset: the five 16-bit name counters, one per terrain, to 0; cdecl ; 0x44e069-0x44e077
frame pop esi; pop ebx; pop ebp; ret                         ; 0x44e07a-0x44e07d
```
