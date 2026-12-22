# 0x41006e ExceptionLibraryInformationGet
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41006e |
| Name | ExceptionLibraryInformationGet |
| Range | 0x41006e-0x410073 5 sha256:f67fec39ab11e8fb5a9c2b7da8e932b168f264285429453e5c0a6602776d501b |
| System | 0 |
| File | 00_program/0x41006e_ExceptionLibraryInformationGet.md |
| Status | written |
| Build order | 0 |
| Tracker | 2498 |
| Rules |  |
| Arguments | cdecl; information:ptr@[esp+4] (two 32-bit values to fill; only passed on, the jump leaves the stack as it is) |
| Returns | none (0x4610a4 fills the two values) |
| Reads | none |
| Writes | none (0x4610a4 writes the caller's two values) |
| Random | none |
| Calls | jmp 0x4610a4 |
| Called by | export __GetExceptDLLinfo |
| Data | none |
| Tests |  |

## What it does

The exported function __GetExceptDLLinfo: one jump to the C runtime routine 0x4610a4, which gives the runtime's exception-handling information to the runtime library that asks for it.

## How it is used

Reached only through the export table; no code of the program calls it.

## Pseudocode

```
return call 0x4610a4     # tail jump; C runtime: the caller's argument 1 (a pointer to two 32-bit values) is filled with the mark 0x82727349 and the address 0x4b3070 of the exception-handling data ; 0x41006e
```
