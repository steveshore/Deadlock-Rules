# 0x4435c5 WantedLevelsOfAllTerritoriesClear
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4435c5 |
| Name | WantedLevelsOfAllTerritoriesClear |
| Range | 0x4435c5-0x4435f8 51 sha256:c7f8614e6b485981660d7462c3605dd99a71606015fe960482609dae8a3c208b |
| System | 2 |
| File | 02_turn_flow/0x4435c5_WantedLevelsOfAllTerritoriesClear.md |
| Status | written |
| Build order | 0 |
| Tracker | 1436;223 |
| Rules | F23.5; Formulas 23 step 3 |
| Arguments | cdecl, no arguments read |
| Returns | none |
| Reads | 0x47fb68:i16 territory count |
| Writes | 0x4f2a8e:territory records + 0x670 wanted levels, 11 32-bit values (resources 0 to 10) cleared in each record 1 to territory count (records 0x6ce bytes each from 0x4f241e; the address is used as a number) |
| Random | none |
| Calls | 0x45f34c |
| Called by | 0x4404a9 EconomyStepOfTurn; 0x443935 RequiredMaterialsCollectAndPay; 0x444316 MissingMaterialsShippingFeeEstimate |
| Data | none |
| Tests |  |

## What it does

Sets every territory's 11 wanted levels (+0x670 + 4 x resource, 44 bytes) to 0, for territory records 1 through the territory count (C runtime memset 0x45f34c once per territory).

## How it is used

Economy pass L-2 (0x4404a9, F23.5); also run at the start of every material payment (0x443935) and by 0x444316 before it checks a cost, so nothing is kept back in the supplying territories.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                           ; 0x4435c5-0x4435c8
i32 number = 1     # territory number                            ; 0x4435c9
while number <= sx16(i16[0x47fb68]) (signed)     # territory count; the jump at 0x4435ce enters at this test ; 0x4435ce, 0x4435ea-0x4435f3
    call 0x45f34c(0x4f2a8e + number * 0x6ce, 0, 0x2c)     # C runtime memset: territory record + 0x670, the 11 wanted levels (resources 0 to 10, 32-bit each) ; 0x4435d0-0x4435e6
    number = number + 1                                          ; 0x4435e9
end
frame pop ebx; pop ebp; ret                                      ; 0x4435f5-0x4435f7
```
