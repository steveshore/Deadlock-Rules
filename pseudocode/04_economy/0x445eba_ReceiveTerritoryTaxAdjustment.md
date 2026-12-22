# 0x445eba ReceiveTerritoryTaxAdjustment
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x445eba |
| Name | ReceiveTerritoryTaxAdjustment |
| Range | 0x445eba-0x445ed8 30 sha256:2d670c8d28d00a8222ad4678da6b5ea9e8423d0e8f2aa1f696eeab06781abbff |
| System | 4 |
| File | 04_economy/0x445eba_ReceiveTerritoryTaxAdjustment.md |
| Status | written |
| Build order | 1 |
| Tracker | 1527;126 |
| Rules | P10 |
| Arguments | stdcall ret 4; command:ptr@[ebp+8] (command 34 record) |
| Returns | none (eax is left as 0x4335f3 left it) |
| Reads | command + 0x10 (u16 player number), + 0x12 (u16 territory number), + 0x14 (i16 adjustment) |
| Writes | none (0x4335f3 writes) |
| Random | none |
| Calls | 0x4335f3 TerritoryTaxAdjustmentApply |
| Called by | 0x44717a ReceivedCommandApply |
| Data | none |
| Tests |  |

## What it does

Receives command 34, a territory tax adjustment (spec P10): it passes the record's player number (+ 0x10, zero-extended), territory number (+ 0x12, zero-extended) and adjustment (+ 0x14, sign-extended) to 0x4335f3, which checks the owner and stores an adjustment of -1, 0 or +1 and ignores any other value.

## How it is used

Its only caller is the command receiver 0x44717a (command 34). The command is sent by 0x445ed8 (P10).

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x445eba-0x445ebb
ptr command = argument 1                                         ; 0x445ebd
call 0x4335f3(zx16(u16[command + 0x10]), zx16(u16[command + 0x12]), sx16(i16[command + 0x14]))     # TerritoryTaxAdjustmentApply(player, territory, adjustment) ; 0x445ec0-0x445ecf
frame pop ebp; ret 4                                             ; 0x445ed4-0x445ed5
```
