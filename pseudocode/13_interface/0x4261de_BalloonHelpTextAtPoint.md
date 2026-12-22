# 0x4261de BalloonHelpTextAtPoint
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4261de |
| Name | BalloonHelpTextAtPoint |
| Range | 0x4261de-0x42621e 64 sha256:ccb418c7d70a4ca3da9bd8fdfde0d364c86a5eb2d911b4aab3db5c0dbf8063ab |
| System | 13 |
| File | 13_interface/0x4261de_BalloonHelpTextAtPoint.md |
| Status | written |
| Build order | 3 |
| Tracker | 849 |
| Rules | F37.10 |
| Arguments | stdcall ret 4; cursor_point:ptr@[ebp+8] (the cursor's point in screen coordinates: i32 x at + 0, i32 y at + 4; the caller passes the GetCursorPos result 0x4bf6f0) |
| Returns | ptr@eax the balloon text: the toolbar item's tooltip name (0x44c701), else the screen part's text (0x42545f), else the landing-site text (0x45cda6); 0 when none of the three gives one |
| Reads | none |
| Writes | none |
| Random | none |
| Calls | 0x44c701 ToolbarTooltipNameAtPoint; 0x42545f BalloonHelpScreenPartTextAtPoint; 0x45cda6 LandingTerritoryHoverText |
| Called by | 0x426256 BalloonHelpOpen |
| Data | none |
| Tests |  |

## What it does

Gives the balloon help text for the cursor point (spec F37.10 .411938): the first that is not 0 of the toolbar item's tooltip name (ToolbarTooltipNameAtPoint 0x44c701), the stats-bar or satellite part's text (BalloonHelpScreenPartTextAtPoint 0x42545f) and the landing-site text (LandingTerritoryHoverText 0x45cda6); 0 when all three give 0.

## How it is used

Called by the balloon opening step 0x426256 with the cursor point it has just read (GetCursorPos into 0x4bf6f0); the result is stored as the balloon text pointer 0x478178, and no balloon opens when it is 0.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi            ; 0x4261de-0x4261e2
ptr cursor_point = argument 1     # the cursor's point in screen coordinates (the caller passes the GetCursorPos result 0x4bf6f0) ; 0x4261e3
ptr text = ToolbarTooltipNameAtPoint 0x44c701(cursor_point)     # the toolbar item's tooltip name ; 0x4261e6-0x4261ec
if text != 0                                                 ; 0x4261ee-0x4261f0
    return text     # jumps to the frame exit                ; 0x4261f2-0x4261f4
end
text = BalloonHelpScreenPartTextAtPoint 0x42545f(cursor_point)     # satellite view, population bar, technology bar, stockpile box ; 0x4261f6-0x4261fc
if text != 0                                                 ; 0x4261fe-0x426200
    return text     # jumps to the frame exit                ; 0x426202-0x426204
end
text = LandingTerritoryHoverText 0x45cda6(cursor_point)     # the landing-site text while the landing stage runs ; 0x426206-0x42620c
if text != 0                                                 ; 0x42620e-0x426210
    return text     # jumps to the frame exit                ; 0x426212-0x426214
end
return 0     # no balloon text                              ; 0x426216
frame pop esi; pop ebx; pop ebp; ret 4                       ; 0x426218-0x42621b
```
