# 0x443935 RequiredMaterialsCollectAndPay
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x443935 |
| Name | RequiredMaterialsCollectAndPay |
| Range | 0x443935-0x443aec 439 sha256:565277bcb53527bf819c73564dc9ffdce76c0acd414a1e87753db2b5e5aaa69e |
| System | 2 |
| File | 02_turn_flow/0x443935_RequiredMaterialsCollectAndPay.md |
| Status | written |
| Build order | 10 |
| Tracker | 1446 |
| Rules | F23.5; F22.1; R1 |
| Arguments | stdcall ret 0xc; territory:ptr@[ebp+8] (territory record that pays; stock of resource k at + 0x3a + 4 x k); cost:ptr@[ebp+0xc] (cost record: + 4 + 4 x resource the amount owed of resource 1 to 10; the metal cost is a metal value at + 0x14, the iron slot); paid:ptr@[ebp+0x10] (the building's or queued unit's paid record: + 4 x resource the amount paid) |
| Returns | u32@eax short bits: 1 << resource for food, energy, wood, electronics or anti-matter still short (0x2, 0x4, 0x8, 0x100, 0x200), 0x10 when metal is still short; 0 when everything is paid |
| Reads | 0x47ff78:i32 metal order (4 32-bit values: resources 7 triidium, 6 endurium, 5 steel, 4 iron); 0x47ff88:i32 metal values (4 32-bit values: 10, 5, 5, 1); cost + 4 + 4 x resource (i32 amount owed, resources 1 to 10; + 0x14 metal cost as metal value); paid + 4 x resource (i32 amount paid); territory + 0x3a + 4 x resource (i32 stock) |
| Writes | territory + 0x3a + 4 x resource (i32 stock, lowered by what is paid: resources 1, 2, 3, 8, 9 and the metals 4 to 7); paid + 4 x resource (i32 amount paid, raised by the same) |
| Random | none |
| Calls | 0x430296 StepLabelDoNothing; 0x4435c5 WantedLevelsOfAllTerritoriesClear; 0x4440a0 MaterialCollectByShipping; 0x443684 MetalValueOfResourceAmounts; 0x443896 MetalValueOfTerritoryStock; 0x4438bd MetalShipInForPayment; 0x430287 DebugLogMessageWrite |
| Called by | 0x42a07a ConstructionSiteMaterialsGather; 0x42a13c QueuedUnitMaterialsGather; 0x443aec BuildingOrUnitPay |
| Data | formula_tables.json#tables.metal_order; formula_tables.json#tables.metal_value; strings.json#tables.code_literals |
| Tests |  |

## What it does

"Collect Req. Res" (spec F23.5, R1): clears all wanted levels, then for each resource 1 to 10 whose cost is above what is paid: food, energy, wood, electronics and anti-matter ship in the whole missing amount (MaterialCollectByShipping 0x4440a0) when the stock does not cover it, then the territory pays the smaller of its stock and the missing amount, and a shortfall left sets bit 1 << resource. Metal (cost + 0x14, a metal value) is owed less the value already paid (0x443684); if that is above the territory's metal value it is shipped in first (0x4438bd), then the territory pays one unit at a time, triidium, endurium, steel, iron, while anything is owed and value is left, the last unit may overpay, and metal still owed sets bit 0x10; steel, endurium, triidium or art owed only writes "Illegal Request for Material" to DEBUG.TXT. All sums and differences are 32-bit and wrap; every comparison is signed.

## How it is used

Called by BuildingOrUnitPay 0x443aec right after the credits are taken, and each end of turn by the gathering passes L-10 (0x42a07a, buildings) and L-11 (0x42a13c, queued units); a result of 0 means all materials are paid (L-10 then sets building flag 0x2).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x10; push ebx; push esi; push edi ; 0x443935-0x44393d
u32 short_bits = 0     # local_0x4                               ; 0x44393e-0x443940
StepLabelDoNothing 0x430296("Collect Req. Res" 0x47ffd9)     # no-op step label ; 0x443943-0x443948
WantedLevelsOfAllTerritoriesClear 0x4435c5()     # nothing is kept back in the supplying territories ; 0x44394d
i32 resource = 1     # local_0x8                                 ; 0x443952
while resource < 11 (signed)     # tested at the end of each pass; the first pass always runs ; 0x443ad6-0x443ada
    if i32[argument 2 cost + 4 + resource * 4] > i32[argument 3 paid + resource * 4] (signed)     # still owed ; 0x443959-0x44396c
        switch resource through index table 0x443987 (11 bytes) and jump table 0x443992 (16 bytes); above 10 (unsigned) takes the first case     # cases from d.sh func ; 0x443972-0x443980
        case 1, 2, 3, 8, 9 (food, energy, wood, electronics, anti-matter; 0 and above 10 never come): i32 held = i32[argument 1 territory + 0x3a + resource * 4]     # stock (eax) ; 0x4439a2-0x4439a8
            i32 missing = i32[argument 2 + 4 + resource * 4] - i32[argument 3 + resource * 4]     # wraps (local_0xc) ; 0x4439ac-0x4439c2
            if missing - held > 0 (signed; the difference wraps)     # the stock does not cover it ; 0x4439c5-0x4439cb
                MaterialCollectByShipping 0x4440a0(argument 1, resource, missing, 1)     # ships the whole missing amount, not missing - held; result not read ; 0x4439cd-0x4439d8
            end
            i32 taken = missing; if i32[argument 1 + 0x3a + resource * 4] < missing (signed), taken = that stock     # the smaller of the stock now held and missing ; 0x4439dd-0x4439fd
            i32[argument 1 + 0x3a + resource * 4] = i32[argument 1 + 0x3a + resource * 4] - taken     # territory stock ; 0x4439ff-0x443a05
            i32[argument 3 + resource * 4] = i32[argument 3 + resource * 4] + taken     # paid ; 0x443a09-0x443a0f
            missing = missing - taken                            ; 0x443a12
            if missing != 0, short_bits = short_bits | (1 << resource)     # still short: bit of the resource ; 0x443a15-0x443a29
            break     # to the next resource                     ; 0x443a2c
        case 4 (metal, paid by value, R1): i32 owed_value = i32[argument 2 + 0x14] - MetalValueOfResourceAmounts 0x443684(argument 3)     # metal cost less the value already paid; wraps (ebx) ; 0x443a31-0x443a3f
            if owed_value > MetalValueOfTerritoryStock 0x443896(argument 1) (signed) ; 0x443a41-0x443a4b
                MetalShipInForPayment 0x4438bd(argument 1, owed_value)     # ship metal in first ; 0x443a4d-0x443a51
            end
            i32 value_left = MetalValueOfTerritoryStock 0x443896(argument 1)     # eax ; 0x443a56-0x443a59
            i32 order_index = 0     # local_0x10                 ; 0x443a5e-0x443a60
            while order_index < 4 (signed)     # tested at the end of each pass; the first pass always runs ; 0x443ab9-0x443abd
                i32 metal = i32[0x47ff78 + order_index * 4]     # metal_order: 7 triidium, 6 endurium, 5 steel, 4 iron (edx) ; 0x443a63-0x443a66
                i32 unit_value = i32[0x47ff88 + order_index * 4]     # metal_value 10, 5, 5, 1 (esi) ; 0x443a6d-0x443a70
                while owed_value > 0 (signed) and value_left > 0 (signed) and i32[argument 1 + 0x3a + metal * 4] != 0     # tested before each pass ; 0x443a77, 0x443aa4-0x443ab4
                    i32 value_of_others = value_left - i32[argument 1 + 0x3a + metal * 4] * unit_value     # signed multiply, lower 32 bits kept; wraps (edi) ; 0x443a79-0x443a85
                    if owed_value >= unit_value (signed) or owed_value > value_of_others (signed) ; 0x443a87-0x443a8d
                        i32[argument 1 + 0x3a + metal * 4] = i32[argument 1 + 0x3a + metal * 4] - 1     # one unit from the stock ; 0x443a8f-0x443a92
                        i32[argument 3 + metal * 4] = i32[argument 3 + metal * 4] + 1     # paid ; 0x443a96-0x443a99
                        owed_value = owed_value - unit_value     # the last unit may overpay ; 0x443a9c
                        value_left = value_left - unit_value     ; 0x443a9e-0x443aa0
                    else
                        value_left = value_of_others     # stock untouched; the next pass subtracts this metal's stock value again ; 0x443aa2
                    end
                end
                order_index = order_index + 1                    ; 0x443ab6
            end
            if owed_value > 0 (signed), short_bits = short_bits | 0x10     # metal still short (bit of resource 4) ; 0x443abf-0x443ac3
            break     # to the next resource                     ; 0x443ac7
        case 5, 6, 7, 10 (steel, endurium, triidium, art): DebugLogMessageWrite 0x430287("Illegal Request for Material" 0x47ffea)     # writes the line to DEBUG.TXT; nothing is paid and no bit is set ; 0x443ac9-0x443ace
        end
    end
    resource = resource + 1                                      ; 0x443ad3
end
return short_bits                                                ; 0x443ae0
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0xc ; 0x443ae3-0x443ae9
```
