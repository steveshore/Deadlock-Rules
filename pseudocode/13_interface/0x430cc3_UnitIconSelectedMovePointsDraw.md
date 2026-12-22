# 0x430cc3 UnitIconSelectedMovePointsDraw
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x430cc3 |
| Name | UnitIconSelectedMovePointsDraw |
| Range | 0x430cc3-0x430cff 60 sha256:dada0491a4482f167a155ed749aaf79a83710ba5a79bac39abfd30fc5fff6137 |
| System | 13 |
| File | 13_interface/0x430cc3_UnitIconSelectedMovePointsDraw.md |
| Status | written |
| Build order | 4 |
| Tracker | 1049 |
| Rules | UI U4.4 |
| Arguments | stdcall ret 0xc; x:i32@[ebp+8] (cell point less 16); y:i32@[ebp+0xc] (cell point less 32); unit:ptr@[ebp+0x10] (unit record) |
| Returns | none |
| Reads | 0x47a5e8:text "%d" (the address is passed only); unit + 0xa (i8 move points left) |
| Writes | [ebp-0x10] the 16-byte text |
| Random | none |
| Calls | 0x461e8c; 0x44fbc1 TextDrawRightAligned |
| Called by | 0x430cff WorldMapViewUnitIconAtStackPlaceDraw |
| Data | none |
| Tests |  |

## What it does

Writes the unit's move points left as a number, right-aligned in a 32-pixel field starting at x, 22 pixels below y, in palette color 13.

## How it is used

Its only caller passes the cell point less (16, 32).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x10     # 16 bytes of locals: the text ; 0x430cc3-0x430cc6
# argument 3 is the unit; u8 text[16] at [ebp - 0x10]
call 0x461e8c(address of text, 0x47a5e8 "%d", sx8(i8[argument 3 + 0xa]))     # C runtime sprintf: the unit's move points left as a signed number; cdecl, the caller removes the arguments ; 0x430cc9-0x430cdf
TextDrawRightAligned 0x44fbc1(argument 1, argument 2 + 22, 32, address of text, 0xd)     # a 32-pixel field from x, 22 pixels below y, palette color 13 ; 0x430ce2-0x430cf4
frame mov esp, ebp; pop ebp; ret 0xc                             ; 0x430cf9-0x430cfc
```
