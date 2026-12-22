# 0x421e68 UnitListErrorDoNothing
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x421e68 |
| Name | UnitListErrorDoNothing |
| Range | 0x421e68-0x421e69 1 sha256:ae3f4619b0413d70d3004b9131c3752153074e45725be13b9a148978895e359e |
| System | 0 |
| File | 00_program/0x421e68_UnitListErrorDoNothing.md |
| Status | written |
| Build order | 0 |
| Tracker | 753 |
| Rules |  |
| Arguments | cdecl; none |
| Returns | none |
| Reads | none |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x421e69 UnitListErrorDebugLogWrite |
| Data | none |
| Tests |  |

## What it does

Does nothing: a lone return instruction.

## How it is used

Called at 0x421efd by 0x421e69 after it has built the error text for a unit record, not for the form without a record. The new version can leave it out.

## Pseudocode

```
frame ret     # nothing else                                 ; 0x421e68
```
