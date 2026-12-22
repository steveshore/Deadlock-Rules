# 0x446b24 MainRoutineStartUpStepEmpty
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x446b24 |
| Name | MainRoutineStartUpStepEmpty |
| Range | 0x446b24-0x446b25 1 sha256:ae3f4619b0413d70d3004b9131c3752153074e45725be13b9a148978895e359e |
| System | 0 |
| File | 00_program/0x446b24_MainRoutineStartUpStepEmpty.md |
| Status | written |
| Build order | 0 |
| Tracker | 1565;155 |
| Rules |  |
| Arguments | cdecl; none |
| Returns | none |
| Reads | none |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x442dd1 MainRoutineAndTurnLoop |
| Data | none |
| Tests |  |

## What it does

Does nothing: its only instruction is ret.

## How it is used

Call 5 of the main routine (0x442ee0): a start-up step left empty in this exe.

## Pseudocode

```
frame ret                                                    ; 0x446b24
```
