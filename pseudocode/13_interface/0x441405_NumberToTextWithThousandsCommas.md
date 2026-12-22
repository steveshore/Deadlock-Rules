# 0x441405 NumberToTextWithThousandsCommas
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x441405 |
| Name | NumberToTextWithThousandsCommas |
| Range | 0x441405-0x441497 146 sha256:e0f39d4f4d5d1eb03413ec99f87e97c306c2ae81ef0844946d78220cf638caae |
| System | 13 |
| File | 13_interface/0x441405_NumberToTextWithThousandsCommas.md |
| Status | written |
| Build order | 0 |
| Tracker | 1392 |
| Rules |  |
| Arguments | stdcall ret 8; number:i32@[ebp+8]; text:ptr@[ebp+0xc] (the caller's buffer, up to 15 bytes written) |
| Returns | ptr@eax the text buffer (argument 2) |
| Reads | none |
| Writes | text:u8 the number as text, ending in a 0 byte |
| Random | none |
| Calls | none |
| Called by | 0x4247b3 StatsBarProductionDraw; 0x427b12 SkirineenMercenaryDialogOfferShow; 0x431a70 WorldMapViewStockpilesDraw; 0x4477f8 BuildUnitDialogDetailsShow; 0x44c27b ToolbarReadoutsRefresh; 0x45615a UnitOrdersDialogControlsFill; 0x456810 BuildingProductionDialogBarReadoutSet; 0x4586fe StatisticsDialogListRowDraw; 0x45aae7 ResearchDialogTechnologyDetailsShow; 0x45bd3c SelectBuildingDialogDetailsShow; 0x45e209 SetTaxRatesDialogReadoutsUpdate |
| Data | none |
| Tests |  |

## What it does

Writes a signed number as decimal text with a comma after every three digits from the right and a minus sign for a negative number, and returns the text.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x14; push ebx; push esi; push edi ; 0x441405-0x44140d
i32 remaining = argument 1     # the number ; 0x44140e
ptr reversed_end = address of reversed_text     # 16-byte local at [ebp - 0x14]: the text is built there from its last character to its first ; 0x441411
ptr output = argument 2 ; 0x441414
i32 digits_in_group = 0     # local [ebp - 4] ; 0x441417-0x441419
if argument 1 < 0 (signed) ; 0x44141c-0x441420
    remaining = 0 - argument 1     # wraps: -2,147,483,648 stays negative, so its remainders below are negative and the characters written for them are not digits ; 0x441422-0x441425
end
if argument 1 == 0 ; 0x441427-0x44142b
    u8[reversed_end] = 0x30     # "0" ; 0x44142d
    reversed_end = reversed_end + 1 ; 0x441430-0x441431
else
    while remaining != 0     # tested before the first pass and at the end of each pass ; 0x441433-0x441435, 0x44146b-0x44146d
        u8[reversed_end] = trunc8((remaining mod 10) + 0x30)     # signed division, rounds toward zero, the remainder kept; 0x30 is "0" ; 0x441437-0x441444
        reversed_end = reversed_end + 1 ; 0x441446
        remaining = remaining / 10     # signed, rounds toward zero, the quotient kept ; 0x441447-0x441451
        digits_in_group = digits_in_group + 1 ; 0x441453
        if digits_in_group == 3 and remaining != 0     # no comma in front of the first digit ; 0x441456-0x441460
            digits_in_group = 0 ; 0x441462-0x441464
            u8[reversed_end] = 0x2c     # "," ; 0x441467
            reversed_end = reversed_end + 1 ; 0x44146a
        end
    end
    if argument 1 < 0 (signed) ; 0x44146f-0x441473
        u8[reversed_end] = 0x2d     # "-" ; 0x441475
        reversed_end = reversed_end + 1 ; 0x441478-0x441479
    end
end
reversed_end = reversed_end - 1     # the last character written ; 0x441480
while reversed_end >= address of reversed_text (unsigned)     # tested before each pass ; 0x441481-0x441486
    u8[output] = u8[reversed_end] ; 0x44147b-0x44147d
    output = output + 1 ; 0x44147f
    reversed_end = reversed_end - 1     # the same instruction as the one before the loop ; 0x441480
end
u8[output] = 0     # ends the text ; 0x441488
return argument 2 ; 0x44148b
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 8 ; 0x44148e-0x441494
```
