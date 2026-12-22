# 0x443516 ShipmentLogClear
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x443516 |
| Name | ShipmentLogClear |
| Range | 0x443516-0x443536 32 sha256:7dcea71af7e63f5faa0d4b586adac540dfdc2408087e4b438fa6a63f7836c809 |
| System | 2 |
| File | 02_turn_flow/0x443516_ShipmentLogClear.md |
| Status | written |
| Build order | 0 |
| Tracker | 1434;222 |
| Rules | F23.5; Formulas 23 step 3 |
| Arguments | cdecl, no arguments read |
| Returns | none (eax is 0 on return) |
| Reads | none |
| Writes | 0x5720ec:shipment log, 100 entries of 20 bytes, 0x7d0 bytes cleared (the address is used as a number); 0x47ff74:i32 shipment log count, set to 0 |
| Random | none |
| Calls | 0x45f34c |
| Called by | 0x4404a9 EconomyStepOfTurn |
| Data | none |
| Tests |  |

## What it does

Economy pass L-1 (F23.5): clears the 100-entry shipment log (2,000 bytes from 0x5720ec, C runtime memset 0x45f34c) and sets its count 0x47ff74 to 0, so the log then holds only this turn's shipments.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x443516-0x443517
call 0x45f34c(0x5720ec, 0, 0x7d0)     # C runtime memset: clear the shipment log, 100 entries of 20 bytes ; 0x443519-0x44352a
u32[0x47ff74] shipment_log_count = 0                             ; 0x44352d-0x44352f
frame pop ebp; ret                                               ; 0x443534-0x443535
```
