# 0x4631f4 TextToUpperCase
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4631f4 |
| Name | TextToUpperCase |
| Range | 0x4631f4-0x463217 35 sha256:a3ffb06bc06e717edf7cfa268183229c5d250dfc03eaf217b72cfc80a29135bc |
| System | 13 |
| File | 13_interface/0x4631f4_TextToUpperCase.md |
| Status | written |
| Build order | 1 |
| Tracker | 2201 |
| Rules | UI U6.6 |
| Arguments | cdecl; text:ptr@[ebp+8] (zero-ended text) |
| Returns | ptr@eax the address of the text (argument 1) |
| Reads | the text, one i8 character at a time |
| Writes | the text, each character replaced by its upper case |
| Random | none |
| Calls | 0x463218 CharacterToUpperCase |
| Called by | 0x444894 CommandCodeInputDialogProcedure |
| Data | none |
| Tests |  |

## What it does

Upper-cases a zero-ended text in place, character by character through 0x463218 (only a to z change), and returns the text's address.

## How it is used

Called only by the Command Code Input dialog (0x444894, at 0x444933) on the typed code before it is compared with the five codes.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi ; 0x4631f4-0x4631f8
ptr text = argument 1 ; 0x4631f9
ptr place = text     # the jump at 0x4631fe passes over the step at 0x463200 ; 0x4631fc-0x4631fe
while upper != 0     # tested at the end of each pass; the first pass always runs ; 0x46320d-0x46320f
    u8 upper = trunc8(CharacterToUpperCase 0x463218(sx8(i8[place])))     # cdecl ; 0x463201-0x46320a
    u8[place] = upper     # the ending zero is written back too ; 0x46320b
    place = place + 1     # the code does this only when another pass follows ; 0x463200
end
return text ; 0x463211
frame pop esi; pop ebx; pop ebp; ret ; 0x463213-0x463216
```
