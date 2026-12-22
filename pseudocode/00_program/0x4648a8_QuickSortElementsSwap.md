# 0x4648a8 QuickSortElementsSwap
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4648a8 |
| Name | QuickSortElementsSwap |
| Range | 0x4648a8-0x4648ce 38 sha256:87beb4aa47b6c49cc43b3c7e50d1aa951ed7e8a7373616f8d3f23c02974ebfe9 |
| System | 0 |
| File | 00_program/0x4648a8_QuickSortElementsSwap.md |
| Status | written |
| Build order | 0 |
| Tracker | 2245 |
| Rules |  |
| Arguments | cdecl; first:ptr@[ebp+8] (first element); second:ptr@[ebp+0xc] (second element) |
| Returns | none |
| Reads | 0x57fbbc:u32 element width of the current sort (read again before each byte); the two elements, width bytes each |
| Writes | the two elements, width bytes each |
| Random | none |
| Calls | none |
| Called by | 0x4648d0 QuickSortStep |
| Data | none |
| Tests |  |

## What it does

Exchanges two elements of the current sort byte by byte, for the width at 0x57fbbc (nothing when it is 0); the two may be the same element, which then stays as it was.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                 ; 0x4648a8-0x4648ac
ptr first_byte = argument 1     # first element                  ; 0x4648ad
ptr second_byte = argument 2     # second element                ; 0x4648b0
u32 index = 0                                                    ; 0x4648b3
while index < u32[0x57fbbc] element_width (unsigned)     # tested first: 0x4648b5 jumps to the test ; 0x4648b5, 0x4648c2-0x4648c8
    u8 second_value = u8[second_byte]                            ; 0x4648b7
    u8 first_value = u8[first_byte]                              ; 0x4648b9
    u8[second_byte] = first_value                                ; 0x4648bb
    second_byte = second_byte + 1                                ; 0x4648bd
    u8[first_byte] = second_value                                ; 0x4648be
    first_byte = first_byte + 1                                  ; 0x4648c0
    index = index + 1                                            ; 0x4648c1
end
frame pop esi; pop ebx; pop ebp; ret                             ; 0x4648ca-0x4648cd
```
