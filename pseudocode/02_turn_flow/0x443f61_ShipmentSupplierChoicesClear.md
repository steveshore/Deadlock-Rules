# 0x443f61 ShipmentSupplierChoicesClear
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x443f61 |
| Name | ShipmentSupplierChoicesClear |
| Range | 0x443f61-0x443f96 53 sha256:9ea811e55f67bcb46b6e6996ad3ecddc0c297f8f045d44da1ba74279734a4fee |
| System | 2 |
| File | 02_turn_flow/0x443f61_ShipmentSupplierChoicesClear.md |
| Status | written |
| Build order | 0 |
| Tracker | 1456 |
| Rules | F23.5 |
| Arguments | cdecl, no arguments read |
| Returns | none (eax is left past the last territory record) |
| Reads | 0x47fb68:i16 territory count; 0x4f241e:territory records, 0x6ce bytes each, territory n at 0x4f241e + 0x6ce x n (the address is used as a number for the loop end); 0x4f2aec:territory record 1, the loop start (the address is used as a number) |
| Writes | territory+0x6c8:ptr supplier territory chosen by 0x443f96, set to 0; territory+0x6cc:u16 its shipping price per unit, set to 0 (for territory records 1 through the territory count) |
| Random | none |
| Calls | none |
| Called by | 0x44427c AllTerritoriesMaterialCollect |
| Data | none |
| Tests |  |

## What it does

Clears, in territory records 1 through the territory count, the supplier that the supplier search 0x443f96 chose for the territory (+0x6c8, 32-bit) and its shipping price per unit (+0x6cc, 16-bit).

## How it is used

Called by the automatic shipping pass L-6 (0x44427c, F23.5) once for each resource 1 to 10, before its first round (0x44428a); the repeated rounds of that resource (jump back to 0x44428f) keep the choices, which 0x4440a0 reads from the receiving territory.

## Pseudocode

```
ptr territory = 0x4f2aec     # territory record 1 (records 0x6ce bytes each from 0x4f241e) ; 0x443f61
while territory <= 0x4f241e + sx16(i16[0x47fb68]) * 0x6ce (unsigned)     # through the record of the last territory (territory count); the jump at 0x443f66 enters at this test ; 0x443f66, 0x443f7e-0x443f93
    u32[territory + 0x6c8] = 0     # supplier territory chosen by 0x443f96 ; 0x443f68-0x443f6a
    u16[territory + 0x6cc] = 0     # its shipping price per unit ; 0x443f70
    territory = territory + 0x6ce     # next territory record     ; 0x443f79
end
frame ret                                                        ; 0x443f95
```
