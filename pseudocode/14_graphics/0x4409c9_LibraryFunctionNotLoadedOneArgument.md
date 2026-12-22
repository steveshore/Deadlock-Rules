# 0x4409c9 LibraryFunctionNotLoadedOneArgument
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4409c9 |
| Name | LibraryFunctionNotLoadedOneArgument |
| Range | 0x4409c9-0x4409d5 12 sha256:834c205e6da5d04d2ecde2ebdb3f0e9a91c70f33060574c4ed6b22bd7540365e |
| System | 14 |
| File | 14_graphics/0x4409c9_LibraryFunctionNotLoadedOneArgument.md |
| Status | written |
| Build order | 0 |
| Tracker | 1379 |
| Rules | UI U10.1 |
| Arguments | stdcall ret 4; one 32-bit argument@[ebp+8], not read |
| Returns | i32@eax 1 |
| Reads | none |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | ptr@0x47fc80; ptr@0x47fc84; ptr@0x47fc88; ptr@0x47fc90; ptr@0x47fc94; ptr@0x47fc98; ptr@0x47fc9c; ptr@0x47fca0; ptr@0x47fca4; ptr@0x47fca8; ptr@0x47fcac; ptr@0x47fcb0; ptr in 0x440b9d |
| Data | none |
| Tests |  |

## What it does

Stands in for an entry point of CTL3D32.DLL, BWCC32.DLL or WING32.DLL that is not loaded: removes one 32-bit argument from the stack and returns 1.

## How it is used

Its address is in the pointer slots 0x47fc80-0x47fc88 and 0x47fc90-0x47fcb0 in the file; the loader keeps it in a slot whose DLL or name is not found, and 0x440b9d puts it back after each FreeLibrary.

## Pseudocode

```
frame push ebp; mov ebp, esp                                    ; 0x4409c9-0x4409ca
return 1     # the one argument is not read                     ; 0x4409cc
frame pop ebp; ret 4                                            ; 0x4409d1-0x4409d2
```
