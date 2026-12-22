# 0x4512c2 MissionResultDebugLabelIgnore
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4512c2 |
| Name | MissionResultDebugLabelIgnore |
| Range | 0x4512c2-0x4512c9 7 sha256:a3f42c7c1cf34805a06c2d564bca0ffc9f0d3eeacd55f65ab1c8024692ea64b5 |
| System | 10 |
| File | 10_missions_events/0x4512c2_MissionResultDebugLabelIgnore.md |
| Status | written |
| Build order | 0 |
| Tracker | 1802 |
| Rules | F27.6 |
| Arguments | stdcall ret 8; unit:ptr@[ebp+8] (unit record); label:ptr@[ebp+0xc] (debug text such as 'spied', 'stole tech', 'sabotaged') |
| Returns | none |
| Reads | none |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x451365 MissionPassResultsApply |
| Data | none |
| Tests | T3-0x4512c2-01 |

## What it does

Does nothing: an empty routine that takes a unit and a debug text naming the mission result and removes the two arguments.

## How it is used

Called by the mission pass 0x451365 after each finished mission: Sabotage 0x4517a0, Spy 0x45189a, Steal Technology 0x451988, Subvert 0x451a50, Poison Land 0x451ae1, Steal Resources 0x451bd2. The new version may leave it out.

## Pseudocode

```
frame push ebp; mov ebp, esp     # does nothing with its two arguments (unit, debug label) ; 0x4512c2-0x4512c3
frame pop ebp; ret 8                                             ; 0x4512c5-0x4512c6
```
