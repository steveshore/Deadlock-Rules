# 0x424ac0 StatsBarPartDrawEmpty
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x424ac0 |
| Name | StatsBarPartDrawEmpty |
| Range | 0x424ac0-0x424ac7 7 sha256:4885a8c499e882b757b67608dd920c59b9d5a2ae84f58e7b203aaa76334f9e8c |
| System | 13 |
| File | 13_interface/0x424ac0_StatsBarPartDrawEmpty.md |
| Status | written |
| Build order | 0 |
| Tracker | 814 |
| Rules | UI U2.4 |
| Arguments | stdcall ret 0xc; three 32-bit arguments, not read |
| Returns | none |
| Reads | none |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | ptr@0x477eec; ptr@0x477f0c; ptr@0x477f2c; ptr@0x477f4c; ptr@0x477f6c |
| Data | none |
| Tests |  |

## What it does

Does nothing: an empty routine that removes its three arguments.

## How it is used

All five screen-part records (0x477ed4, 32 bytes each) hold its address as their draw routine (+ 0x18), but no code calls it through them (UI U2.4).

## Pseudocode

```
frame push ebp; mov ebp, esp                                 ; 0x424ac0-0x424ac1
# nothing is done
frame pop ebp; ret 0xc                                       ; 0x424ac3-0x424ac4
```
