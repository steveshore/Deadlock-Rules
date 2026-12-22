# 0x448f63 SettlementPictureGroundNoiseTableFill
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x448f63 |
| Name | SettlementPictureGroundNoiseTableFill |
| Range | 0x448f63-0x448f8b 40 sha256:17a98e1a004b3a4fdd8f955f9861fe3b28a6052776bbbe1080040d9b315a8ff9 |
| System | 14 |
| File | 14_graphics/0x448f63_SettlementPictureGroundNoiseTableFill.md |
| Status | written |
| Build order | 1 |
| Tracker | 1620 |
| Rules | UI U9.2 |
| Arguments | cdecl, no arguments |
| Returns | none (eax is 0) |
| Reads | none |
| Writes | 0x577c68-0x577f68:i32 noise table (192 values 0 to 127); 0x577f68:i32 noise index (set to 0) |
| Random | first generator xN @0x448f69 loop |
| Calls | 0x440696 FirstGeneratorNext |
| Called by | 0x449bd3 SettlementPictureGroundMake |
| Data | none |
| Tests | T3-0x448f63-01 |

## What it does

Fills the ground picture's noise table 0x577c68 with 192 values, entry 0 to 191 in order, each the low 7 bits (0 to 127) of one draw of the first generator (0x440696), then sets the noise index 0x577f68 to 0.

## How it is used

Draw order: exactly 192 draws of the first generator, one per table entry from 0 to 191, every time the ground picture is made (0x449bd3, after 0x448f48); the routine calls nothing else.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                           ; 0x448f63-0x448f66
i32 index = 0                                                    ; 0x448f67
while index < 192 (signed)     # tested at the end of each pass; the first pass always runs ; 0x448f79-0x448f7f
    i32 value = FirstGeneratorNext 0x440696()     # one draw, 0 to 32,767 ; 0x448f69
    i32[0x577c68 + index * 4] noise_table = value & 0x7f     # 0 to 127 ; 0x448f6e-0x448f71
    index = index + 1                                            ; 0x448f78
end
i32[0x577f68] noise_index = 0                                    ; 0x448f81-0x448f83
frame pop ebx; pop ebp; ret                                      ; 0x448f88-0x448f8a
```
