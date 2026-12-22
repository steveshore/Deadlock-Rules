# 0x4436ef NotEnoughStuffBoxShow
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4436ef |
| Name | NotEnoughStuffBoxShow |
| Range | 0x4436ef-0x4437dc 237 sha256:ffc6561df8ff5b75feca57ca0f68d8da8c8e48987c9d2cc0da47046a4326eee7 |
| System | 3 |
| File | 03_territories/0x4436ef_NotEnoughStuffBoxShow.md |
| Status | written |
| Build order | 1 |
| Tracker | 1441 |
| Rules | Formulas 19 |
| Arguments | stdcall ret 0xc; name:ptr@[ebp+8] (name text of the building or unit type); shortfall:u32@[ebp+0xc] (bit k: amount k of the price is missing, k 0 to 11; 0x1000: the technology is not known); price:ptr@[ebp+0x10] (13 32-bit numbers: + 4 + 4k amount k, + 0x30 technology) |
| Returns | none |
| Reads | 0x4a1764:ptr text "To build a %s you will need:\n"; 0x4a1768:ptr text "Tech: %s\n"; 0x4a176c:ptr text "Not enough Stuff!"; 0x4a10f0-0x4a1120:ptr resource words 0 to 10 (credits ... art, iron as "metal"), and item 11 read at 0x4a111c, the first 16-bit value of the next table; 0x498bf8:ptr technology table + 0x14 name string of a technology (40-byte records); 0x47ffd2 text "%d %s\n"; 0x47ffd7 text "\n"; 0x481bcc picture record of the message box (the address is passed); price+0x4:i32 amounts 0 to 11 (to + 0x30); price+0x30:i32 technology |
| Writes | none |
| Random | none |
| Calls | 0x461e8c; 0x45f37c; 0x45a5fc MessageBoxShow |
| Called by | 0x429329 BuildingStart; 0x429696 UnitQueueAddUnit; 0x45c074 SelectBuildingDialogCommand |
| Data | strings.json#tables.string_pointers; strings.json#tables.code_literals; strings.json#tables.help_tree; technologies.csv |
| Tests |  |

## What it does

Shows the "Not enough Stuff!" message box (Formulas 19, .470621): "To build a <name> you will need:", one line "<amount> <resource word>" for each set bit 0 to 11 of the shortfall, an empty line, and "Tech: <technology name>" when bit 0x1000 is set.

## How it is used

Every caller builds the shortfall with BuildingOrUnitPaymentCheck 0x4437dc, which sets only bit 0x1 (credits) and 0x1000, and shows the box only for the local player.

## Pseudocode

```
frame push ebp; mov ebp, esp; reserve 0x440 bytes (text at ebp - 0x400, line at ebp - 0x440); push ebx; push esi; push edi ; 0x4436ef-0x4436fa
u32 shortfall = argument 2     # bits of what is missing: bit k amount k of the price, 0x1000 the technology ; 0x4436fb
call 0x461e8c(text, u32[0x4a1764], argument 1 name)     # sprintf(text, "To build a %s you will need:\n", name) (cdecl) ; 0x4436fe-0x443713
i32 k = 0                                                       ; 0x443716
u32 bit = 1                                                     ; 0x443718
while k < 12 (signed)     # 12 items, 0 to 11; test at the loop end ; 0x44375c-0x44375f
    if bit & shortfall != 0                                     ; 0x44371d-0x44371f
        call 0x461e8c(line, 0x47ffd2, i32[argument 3 price + 4 + k * 4], u32[0x4a10f0 + k * 4])     # sprintf(line, "%d %s\n", amount k of the price, resource word k) (cdecl) ; 0x443721-0x443740
        call 0x45f37c(text, line)     # strcat (cdecl)          ; 0x443743-0x443756
    end
    k = k + 1                                                   ; 0x443759
    bit = bit + bit                                             ; 0x44375a
end
call 0x45f37c(text, 0x47ffd7)     # strcat(text, "\n"), once after the list (cdecl) ; 0x443761-0x443772
if shortfall & 0x1000 != 0     # the technology is not known   ; 0x443775-0x44377b
    i32 technology = i32[argument 3 price + 0x30]               ; 0x44377d-0x443780
    call 0x461e8c(line, u32[0x4a1768], u32[0x498bf8 + technology * 40])     # sprintf(line, "Tech: %s\n", name of the technology) (cdecl) ; 0x443783-0x44379f
    call 0x45f37c(text, line)     # strcat (cdecl)              ; 0x4437a2-0x4437b5
end
MessageBoxShow 0x45a5fc(u32[0x4a176c], text, 4, 0, 0x481bcc)     # message box: title "Not enough Stuff!", the text, type 4, help 0, picture record 0x481bcc; the answer is not used ; 0x4437b8-0x4437ce
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0xc ; 0x4437d3-0x4437d9
```
