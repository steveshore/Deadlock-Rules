# 0x427b12 SkirineenMercenaryDialogOfferShow
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x427b12 |
| Name | SkirineenMercenaryDialogOfferShow |
| Range | 0x427b12-0x427bbb 169 sha256:5afce0af8423e37dc8992ee849c1a85854e27890dca96ce0294e41bbf9ae0b89 |
| System | 13 |
| File | 13_interface/0x427b12_SkirineenMercenaryDialogOfferShow.md |
| Status | written |
| Build order | 4 |
| Tracker | 891 |
| Rules |  |
| Arguments | stdcall ret 8; dialog:ptr@[ebp+8] (window of the Skirineen mercenary dialog, template 12700); row:i32@[ebp+0xc] (row of the offer list, -1 for none) |
| Returns | none (eax is left as 0x455e35 left it) |
| Reads | 0x4bf890:u32 open mercenary offer list (8-byte entries): + 0 offer number; 0x4bf894:i32 open mercenary offer list + 4 price; 0x47826c:u32 mercenary table + 4 unit type (36-byte records from 0x478268); 0x498540:ptr unit table, 24-byte records by unit type: + 0 name; 0x4a1400:ptr text '%s credits'; 0x4dd920:u8 local player (low byte) |
| Writes | the 20-byte local price text (ebp-0x14); the 64-byte local number text (ebp-0x54); the 0x5c-byte local blank map unit record (ebp-0xb0): + 0x6 (u8 type), + 0x8 (u8 owner) |
| Random | none |
| Calls | 0x465a55; 0x441405 NumberToTextWithThousandsCommas; 0x461e8c; 0x45f34c; 0x455e35 UnitDetailsTextFill |
| Called by | 0x427c82 SkirineenMercenaryDialogInitialize; 0x427d5b SkirineenMercenaryDialogCommand |
| Data | units.csv; strings.json#tables.name_tables.mercenary_offer_names; strings.json#tables.string_pointers; dialogs.json#dialogs.12700 |
| Tests |  |

## What it does

Shows one mercenary offer in the panel of the Skirineen mercenary dialog 12700: the price as 'n credits' with thousands commas in control 22 and the unit type's figures in control 15 (0x455e35, from a blank unit record of that type owned by the local player). It also sets the type's name into control 14, which the template lacks; with no row it shows unit type 0 and 0 credits.

## How it is used

The initialization 0x427c82 calls it for row 0, and 0x427d5b for the selected row on every notification of the list but a double-click.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0xb0; push ebx; push esi; push edi ; 0x427b12-0x427b1d
# local_0x14 is the 20-byte price text, local_0x54 the 64-byte number text, local_0xb0 a blank map unit record of 0x5c bytes
i32 row = argument 2     # row of the offer list, -1 for none ; 0x427b1e
ptr dialog = argument 1                                      ; 0x427b21
if row >= 0 (signed)                                         ; 0x427b24-0x427b26
    u32 offer = u32[0x4bf890 + row * 8]     # open mercenary offer list: offer number ; 0x427b28
    u32 unit_type = u32[0x47826c + offer * 36]     # mercenary table + 4 unit type ; 0x427b2f-0x427b32
    i32 price = i32[0x4bf894 + row * 8]     # open mercenary offer list + 4 price ; 0x427b39-0x427b40
else
    unit_type = 0                                            ; 0x427b42
    price = 0                                                ; 0x427b44
end
SetDlgItemTextA 0x465a55(dialog, 14, u32[0x498540 + unit_type * 24] unit_type_name)     # control 14 (0xe); template 12700 has no such control, so nothing shows it ; 0x427b46-0x427b53
ptr number_text = NumberToTextWithThousandsCommas 0x441405(price, address of local_0x54)     # returns the address it was given ; 0x427b58-0x427b5d
call 0x461e8c(address of local_0x14, u32[0x4a1400] "%s credits", number_text)     # C runtime sprintf; cdecl, the caller removes 12 bytes ; 0x427b62-0x427b72
SetDlgItemTextA 0x465a55(dialog, 22, address of local_0x14)     # control 22 (0x16), the price ; 0x427b75-0x427b7c
call 0x45f34c(address of local_0xb0, 0, 0x5c)     # C runtime memset: the blank unit record set to 0; cdecl ; 0x427b81-0x427b91
u8[address of local_0xb0 + 6] = trunc8(unit_type)     # map unit + 0x6 type (local_0xaa) ; 0x427b94
u8[address of local_0xb0 + 8] = u8[0x4dd920] local_player     # map unit + 0x8 owner (local_0xa8) ; 0x427b9a-0x427b9f
UnitDetailsTextFill 0x455e35(dialog, address of local_0xb0)     # control 15, the unit type's figures ; 0x427ba5-0x427bad
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 8 ; 0x427bb2-0x427bb8
```
