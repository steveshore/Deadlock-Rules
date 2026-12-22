# 0x44f70c TextNewlinesToSpaces
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44f70c |
| Name | TextNewlinesToSpaces |
| Range | 0x44f70c-0x44f726 26 sha256:60c579eba91d7b80894808297b8673f6d9136a8a6e44df02b9246c1b07e6527c |
| System | 14 |
| File | 14_graphics/0x44f70c_TextNewlinesToSpaces.md |
| Status | written |
| Build order | 0 |
| Tracker | 1759 |
| Rules | UI U10.1 |
| Arguments | stdcall ret 4; text:ptr@[ebp+8] (text ended by a 0 byte, changed in place) |
| Returns | none |
| Reads | text bytes |
| Writes | text bytes (each newline 0x0a becomes a space 0x20) |
| Random | none |
| Calls | none |
| Called by | 0x44f726 TextWrapAtSpacesToWidth |
| Data | none |
| Tests |  |

## What it does

Turns every newline (byte 0x0a) of a text into a space (0x20), in place, up to the ending 0 byte.

## How it is used

Called first by the wrap to a width 0x44f726, so that a text is wrapped again from one long line (UI U10.1 .104819).

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x44f70c-0x44f70d
ptr character = argument 1     # the text, ended by a 0 byte; changed in place ; 0x44f70f
while u8[character] != 0     # tested before each pass: the jump at 0x44f712 goes to the test first ; 0x44f712, 0x44f71d-0x44f720
    if u8[character] == 0xa, u8[character] = 0x20     # a newline becomes a space ; 0x44f714-0x44f719
    character = character + 1                                    ; 0x44f71c
end
frame pop ebp; ret 4                                             ; 0x44f722-0x44f723
```
