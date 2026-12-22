# 0x415a7a ComputerPlayerCustomMessageReactionEmpty
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x415a7a |
| Name | ComputerPlayerCustomMessageReactionEmpty |
| Range | 0x415a7a-0x415a81 7 sha256:4885a8c499e882b757b67608dd920c59b9d5a2ae84f58e7b203aaa76334f9e8c |
| System | 12 |
| File | 12_computer_players/0x415a7a_ComputerPlayerCustomMessageReactionEmpty.md |
| Status | written |
| Build order | 0 |
| Tracker | 529 |
| Rules | Formulas 33; Diplomacy (.41229) |
| Arguments | stdcall ret 0xc; player:i32@[ebp+8] (the computer recipient, not read); sender:i32@[ebp+0xc] (not read); text:ptr@[ebp+0x10] (the custom message text, not read) |
| Returns | none |
| Reads | none |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | ptr@0x470b20; ptr@0x470b38; ptr@0x470b50; ptr@0x470b68; ptr@0x470b80 |
| Data | none |
| Tests |  |

## What it does

Does nothing: the fifth slot of every computer personality's record (personality table 0x470b10 + 0x10), the reaction to a custom chat message, is this empty routine for all five personalities.

## How it is used

Called through the personality table at 0x42afdd in 0x42aefc (show a custom diplomacy message), once for each computer colony among the recipients, with (recipient, sender, text).

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x415a7a-0x415a7b
# nothing: the three arguments (computer player, sender, message text) are not read
frame pop ebp; ret 0xc                                           ; 0x415a7d-0x415a7e
```
