# 0x41804c DefenseMinisterFollowUpEmpty
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41804c |
| Name | DefenseMinisterFollowUpEmpty |
| Range | 0x41804c-0x418053 7 sha256:a3f42c7c1cf34805a06c2d564bca0ffc9f0d3eeacd55f65ab1c8024692ea64b5 |
| System | 12 |
| File | 12_computer_players/0x41804c_DefenseMinisterFollowUpEmpty.md |
| Status | written |
| Build order | 0 |
| Tracker | 576 |
| Rules | F33.9 |
| Arguments | stdcall ret 8; player:i32@[ebp+8] (player number, not read); slot:ptr@[ebp+0xc] (minister slot record, not read) |
| Returns | none |
| Reads | none |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | ptr@0x470b94 |
| Data | none |
| Tests |  |

## What it does

Does nothing: the Defense minister's follow-up step (minister table 0x470b88 entry 0 + 0xc, at 0x470b94), which the phase runner 0x412eef calls in phase 2 with the player and the minister's slot (F33.9).

## Pseudocode

```
frame push ebp; mov ebp, esp     # empty: arguments not read ; 0x41804c-0x41804d
frame pop ebp; ret 8                                         ; 0x41804f-0x418050
```
