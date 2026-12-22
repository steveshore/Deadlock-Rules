# 0x463218 CharacterToUpperCase
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x463218 |
| Name | CharacterToUpperCase |
| Range | 0x463218-0x463240 40 sha256:8220b25ebb8527d57d6ddddb892a1283f99789c6c49586365210508b13c4014e |
| System | 13 |
| File | 13_interface/0x463218_CharacterToUpperCase.md |
| Status | written |
| Build order | 0 |
| Tracker | 2202 |
| Rules | UI U6.6 |
| Arguments | cdecl; character:i32@[ebp+8] |
| Returns | i32@eax -1 for -1; else the low byte of the character, 0 to 255, less 0x20 when it is a to z |
| Reads | 0x4b3c49:u8 character class table, one byte per character 0 to 255 (value 8 set for a to z) |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x45f514; 0x4631f4 TextToUpperCase |
| Data | none |
| Tests |  |

## What it does

The C runtime's toupper: returns -1 for -1, else the low byte of the character, with a to z changed to A to Z.

## How it is used

Used by the upper-casing of the command-code text 0x4631f4 (U6.6) and by the case-blind compare 0x45f514, which compares the command line with the launch words at 0x442e1d.

## Pseudocode

```
frame push ebp; mov ebp, esp ; 0x463218-0x463219
i32 character = argument 1 ; 0x46321b
if character == -1     # the C runtime's end-of-file value; all 32 bits are tested ; 0x46321e-0x463221
    return -1     # with its own frame exit ; 0x463223-0x463227
end
u32 low_byte = zx8(trunc8(character)) ; 0x463228-0x46322a
if (u8[0x4b3c49 + low_byte] & 8) != 0     # 0x4b3c49 character class table, one byte per character; value 8 is set for a to z only ; 0x46322c-0x463233
    return low_byte - 0x20     # with its own frame exit ; 0x463235-0x46323b
end
return low_byte ; 0x46323c
frame pop ebp; ret ; 0x46323e-0x46323f
```
