# 0x45c66a LandingPickPrepare
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45c66a |
| Name | LandingPickPrepare |
| Range | 0x45c66a-0x45c6c7 93 sha256:78e2a6eb077301de1e1f778e2336978a14982a6600df746d065f7acc973d0037 |
| System | 1 |
| File | 01_setup_world/0x45c66a_LandingPickPrepare.md |
| Status | written |
| Build order | 1 |
| Tracker | 2003 |
| Rules | F29.1 |
| Arguments | cdecl; none |
| Returns | none (eax is left as the last step left it) |
| Reads | 0x4af4d4:i32 picked territory of the territory-picker dialogs (-1 none) |
| Writes | 0x4af4d4:i32 picked territory of the territory-picker dialogs (the first territory a human may land on, or -1); 0x4f243a:u32 territory records + 0x1c flags (territory n at 0x4f241e + 0x6ce x n + 0x1c): bit 0x2 picked set on the picked territory |
| Random | none |
| Calls | 0x4350f5 FlagBitsOfAllTerritoriesClear; 0x45c58c LandingBarredTerritoriesMark; 0x45c62d LandingFirstAllowedTerritory |
| Called by | 0x45c6c7 LandingDialogPickingPlayerShow; 0x45c91e LandingDialogInitialize |
| Data | none |
| Tests |  |

## What it does

Prepares a human landing pick (spec F29.1): clears flag bits 0x4 and 0x2 of every territory, bars ocean, owned and next-to-owned territories (0x45c58c with 0) and takes the first territory still allowed (0x45c62d); when there is none it clears and marks again barring only ocean and owned territories (0x45c58c with 1) and looks again. The result goes to 0x4af4d4, and a found territory gets flag 0x2 (shown as picked).

## How it is used

Called by the landing screen's initialization 0x45c91e (at 0x45c92b) and by LandingDialogPickingPlayerShow 0x45c6c7 in both of its branches (0x45c6e1 on the machine whose colony picks, 0x45c72e on every other machine), so it runs before every pick on every machine, computer colonies' picks included.

## Pseudocode

```
frame push ebp; mov ebp, esp                                    ; 0x45c66a-0x45c66b
i32[0x4af4d4] = -1     # 0x4af4d4 picked territory of the territory-picker dialogs: none yet ; 0x45c66d
FlagBitsOfAllTerritoriesClear 0x4350f5(6)     # clear bits 0x4 (barred for landing) and 0x2 (picked) of every territory ; 0x45c677-0x45c679
LandingBarredTerritoriesMark 0x45c58c(0)     # bar ocean, owned and next-to-owned territories ; 0x45c67e-0x45c680
i32 first_allowed = LandingFirstAllowedTerritory 0x45c62d()     # -1 when there is none ; 0x45c685
i32[0x4af4d4] = first_allowed                                   ; 0x45c68a
if first_allowed + 1 == 0     # none allowed: redo the marking with only ocean and owned territories barred ; 0x45c68f-0x45c690
    FlagBitsOfAllTerritoriesClear 0x4350f5(6)                   ; 0x45c692-0x45c694
    LandingBarredTerritoriesMark 0x45c58c(1)                    ; 0x45c699-0x45c69b
    first_allowed = LandingFirstAllowedTerritory 0x45c62d()     ; 0x45c6a0
    i32[0x4af4d4] = first_allowed                               ; 0x45c6a5
end
if i32[0x4af4d4] != -1     # a territory was found ; 0x45c6aa-0x45c6b1
    u32[0x4f241e + i32[0x4af4d4] * 0x6ce + 0x1c] = u32[0x4f241e + i32[0x4af4d4] * 0x6ce + 0x1c] | 2     # territory flags (0x4f243a): mark it picked; index x 0x367 x 2, signed product, lower 32 bits kept ; 0x45c6b3-0x45c6bd
end
frame pop ebp; ret                                              ; 0x45c6c5-0x45c6c6
```
