# 0x4216e5 SpriteScriptSwitchOnVariable
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4216e5 |
| Name | SpriteScriptSwitchOnVariable |
| Range | 0x4216e5-0x4216fb 22 sha256:ccc8cfc20fafe360ed80b7b25c7d4f6e01ef5073bc970a3353c261f88bc23987 |
| System | 14 |
| File | 14_graphics/0x4216e5_SpriteScriptSwitchOnVariable.md |
| Status | written |
| Build order | 0 |
| Tracker | 740 |
| Rules | Assets: audio |
| Arguments | stdcall ret 8; script_pointer_address:ptr@[ebp+8] (address of the interpreter's script pointer, which points just past the variable 16-bit value of the switch); value:i32@[ebp+0xc] (the value of the script variable, read signed from sprite 16-bit value +0x2c + 2 x variable) |
| Returns | none |
| Reads | script_pointer_address +0:ptr script pointer; script pointer + 4 x value:ptr the table entry |
| Writes | script_pointer_address +0:ptr script pointer (the chosen table entry) |
| Random | none |
| Calls | none |
| Called by | 0x421ac3 SpriteScriptsAndMovesStep |
| Data | sprite_groups.json#animation |
| Tests | T3-0x4216e5-01 |

## What it does

Carries out the switch 16-bit value (0x8002) of an animation script: the script pointer is replaced by the 32-bit address held at entry number value of the table of addresses that follows the variable 16-bit value. There is no bounds check, so a value outside the table reads whatever lies there.

## How it is used

Called by the script interpreter 0x421ac3 at 0x421bae with the address of its local script pointer [ebp-8] and the variable's value.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x4216e5-0x4216e6
ptr script_pointer_address = argument 1     # the interpreter's script pointer, just past the variable 16-bit value ; 0x4216e8
ptr script_pointer = u32[script_pointer_address]                 ; 0x4216eb
i32 value = argument 2     # the variable's value                ; 0x4216ed-0x4216f0
u32[script_pointer_address] = u32[script_pointer + value * 4]     # the table entry number value; no bounds check ; 0x4216f2-0x4216f5
frame pop ebp; ret 8                                             ; 0x4216f7-0x4216f8
```
