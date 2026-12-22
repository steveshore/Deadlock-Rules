# 0x4409d5 LibraryStubReturnOne
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4409d5 |
| Name | LibraryStubReturnOne |
| Range | 0x4409d5-0x4409db 6 sha256:2db31f4e09597946e56e859813bfdad7046d457c32332c3a882654d1e3ffdf67 |
| System | 13 |
| File | 13_interface/0x4409d5_LibraryStubReturnOne.md |
| Status | written |
| Build order | 0 |
| Tracker | 2499 |
| Rules |  |
| Arguments | cdecl; none |
| Returns | i32@eax 1 |
| Reads | none |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | ptr@0x47fc8c; ptr in 0x440b9d |
| Data | none |
| Tests |  |

## What it does

Stand-in for a library function that takes no stack arguments: returns 1.

## How it is used

It is the value of the Ctl3dColorChange pointer 0x47fc8c in the file and after the libraries are unloaded (0x440bd9); the message pump 0x4411b8 calls that pointer for message 0x15 (WM_SYSCOLORCHANGE).

## Pseudocode

```
return 1 ; 0x4409d5
frame ret ; 0x4409da
```
