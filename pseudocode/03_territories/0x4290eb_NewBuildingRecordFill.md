# 0x4290eb NewBuildingRecordFill
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4290eb |
| Name | NewBuildingRecordFill |
| Range | 0x4290eb-0x42922b 320 sha256:9a46408dd57a6de3f75c17994dbb53682e33f5927c3c9c673123148c8d9afce0 |
| System | 3 |
| File | 03_territories/0x4290eb_NewBuildingRecordFill.md |
| Status | written |
| Build order | 2 |
| Tracker | 926 |
| Rules | G12; Assets: Buildings |
| Arguments | stdcall ret 0x14; territory:ptr@[ebp+8] (territory record); building:ptr@[ebp+0xc] (the building record taken from the free list); type:i32@[ebp+0x10] (building type 1 to 34); square:u8@[ebp+0x14] (anchor square 0 to 35); labor:u16@[ebp+0x18] (labor left: the price's labor, or 0 when placed automatically) |
| Returns | none |
| Reads | 0x4979ab:u8 building table byte 7 family (0x4979a4 + 40 x type); 0x4ed50e:i8 player records + 2 race (0x4ed50c + 0x25e x owner); 0x4ed50c player records of 0x25e bytes (the address is used as a number: the owner's record); territory+0x1a:i16 territory number; territory+0x20:i8 owner (-1 none) |
| Writes | building+0x2:u16 flags = 4 (switched on); building+0x4:u8 type; building+0x5:u8 family; building+0x6:u8 race; building+0x7:u8 square; building+0x8:i16 territory number; building+0xa:u16 unused = 0; building+0xc:i16 City Center number; building+0x10:i16 launch ocean = 0; building+0x12:u16 tried mark = 0; building+0x14:u16 labor left; building+0x16:u16 upgrade progress = 0; building+0x18:u8 workers = 0; building+0x19:u8 bar shares 0 to 4 = 0; building+0x1e:u8 bar codes 0 to 4 = 0; building+0x23:u8 queue places 0 to 3 = 0; building+0x28:u16 queue labor, 4 values = 0; building+0x30:i32 materials received, 11 = 0; building+0x5c:i32 queue materials, 4 x 11 = 0 |
| Random | none |
| Calls | 0x42958a CityCenterCountOfPlayer; 0x45f34c; 0x429ad6 BuildingBarKindsSet; 0x428559 BuildingBarSharesReset |
| Called by | 0x429329 BuildingStart; 0x4294c2 AutomaticBuildingPlace |
| Data | buildings.csv |
| Tests |  |

## What it does

Fills a new building record (G12): type, family, square, territory number and labor left; switched on; no workers, empty queue, nothing received; a City Center of an owned territory stores the owner's City Center count - 1 (low 8 bits, sign-extended) in + 0xc, else 0. It sets the bar kinds (only when the territory has an owner) and resets the shares, and Housing, Apartment Complex, Luxury Housing, Art Complex and City Center store the owner's race in + 0x6, else 0.

## How it is used

Called by the start of a building, 0x429329 (labor of the price), and by automatic placement, 0x4294c2 (labor 0, so it is finished at once); the record number + 0x0, minister + 0xe, the bytes + 0xf and + 0x27 and the list pointers are left as they were (0 in a record from the free list, which 0x428b39 and the loader clear).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi     ; 0x4290eb-0x4290f0
i32 type = argument 3     # building type 1 to 34                ; 0x4290f1
ptr building = argument 2     # the building record to fill      ; 0x4290f4
ptr territory = argument 1                                      ; 0x4290f7
u8[building + 0x4] type = trunc8(type)                          ; 0x4290fa-0x4290fc
u8[building + 0x5] family = u8[0x4979ab + type * 40]     # building table byte 7 family ; 0x4290ff-0x429109
u16[building + 0x2] flags = 4     # switched on; the whole 16-bit value ; 0x42910c
u8[building + 0x7] square = u8 argument 4     # anchor square 0 to 35 ; 0x429112-0x429115
u16[building + 0x8] territory_number = u16[territory + 0x1a]    ; 0x429118-0x42911c
u16[building + 0xa] = 0     # unused                            ; 0x429120
u16[building + 0x14] labor_left = u16 argument 5     # labor of the price, or 0 when placed automatically ; 0x429126-0x42912a
if type == 33 and sx8(i8[territory + 0x20]) owner + 1 != 0     # a City Center of an owned territory ; 0x42912e-0x429138
    i32 count = CityCenterCountOfPlayer 0x42958a(sx8(i8[territory + 0x20]) owner)     # stdcall ; 0x42913a-0x42913f
    u16[building + 0xc] city_center_number = sx8(trunc8(count - 1))     # the low 8 bits of count - 1, sign-extended ; 0x429144-0x429148
else                                                            ; 0x42914c
    u16[building + 0xc] city_center_number = 0                  ; 0x42914e
end
u16[building + 0x10] launch_ocean = 0                           ; 0x429154
u16[building + 0x12] tried_mark = 0                             ; 0x42915a
u16[building + 0x16] upgrade_progress = 0                       ; 0x429160
u8[building + 0x18] workers = 0                                 ; 0x429166
call 0x45f34c(building + 0x19, 0, 5)     # memset: bar shares 0 to 4 (cdecl) ; 0x42916a-0x429177
call 0x45f34c(building + 0x1e, 0, 5)     # memset: bar codes 0 to 4 (cdecl) ; 0x42917a-0x429187
call 0x45f34c(building + 0x23, 0, 4)     # memset: unit queue places 0 to 3 (cdecl) ; 0x42918a-0x429197
call 0x45f34c(building + 0x28, 0, 8)     # memset: queue labor, 4 16-bit values (cdecl) ; 0x42919a-0x4291a7
call 0x45f34c(building + 0x30, 0, 0x2c)     # memset: materials received, 11 32-bit numbers (cdecl) ; 0x4291aa-0x4291b7
call 0x45f34c(building + 0x5c, 0, 0xb0)     # memset: queue materials, 4 x 11 32-bit numbers (cdecl) ; 0x4291ba-0x4291ca
if sx8(i8[territory + 0x20]) owner + 1 != 0     # the territory has an owner ; 0x4291cd-0x4291d2
    BuildingBarKindsSet 0x429ad6(0x4ed50c + sx8(i8[territory + 0x20]) owner * 0x25e, building)     # owner's player record (signed product, lower 32 bits kept) ; 0x4291d4-0x4291e6
end
BuildingBarSharesReset 0x428559(building)                       ; 0x4291eb-0x4291ec
if type == 1 or type == 2 or type == 3 or type == 33 or type == 22     # Housing, Apartment Complex, Luxury Housing, City Center, Art Complex ; 0x4291f1-0x429208
    u8[building + 0x6] race = u8[0x4ed50e + sx8(i8[territory + 0x20]) owner * 0x25e]     # player records + 2 race of the owner; no check for owner -1 here ; 0x42920a-0x42921b
else                                                            ; 0x42921e
    u8[building + 0x6] race = 0                                 ; 0x429220
end
frame pop edi; pop esi; pop ebx; pop ebp; ret 0x14              ; 0x429224-0x429228
```
