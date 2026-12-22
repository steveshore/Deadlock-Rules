# 0x454694 VideoSmackerLibraryFree
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x454694 |
| Name | VideoSmackerLibraryFree |
| Range | 0x454694-0x4546ad 25 sha256:c8be87ff0439b73c5d93865b5e0dd470bc5ad4bc5c646a58b15fffb150dcee36 |
| System | 13 |
| File | 13_interface/0x454694_VideoSmackerLibraryFree.md |
| Status | written |
| Build order | 0 |
| Tracker | 1872;164 |
| Rules | Appendix: Developer labels |
| Arguments | cdecl, none |
| Returns | none |
| Reads | 0x57e998:ptr SMACKW32.DLL module handle |
| Writes | none |
| Random | none |
| Calls | 0x46583f |
| Called by | 0x441073 ProgramExitCleanUpAndQuit; 0x442dd1 MainRoutineAndTurnLoop |
| Data | none |
| Tests |  |

## What it does

Unloads SMACKW32.DLL (FreeLibrary) when its module handle 0x57e998 is not 0; the handle is not cleared. The developers' name is FreeSmacker.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x454694-0x454695
if u32[0x57e998] smacker_library != 0     # SMACKW32.DLL is loaded ; 0x454697-0x45469e
    FreeLibrary 0x46583f(u32[0x57e998])     # the handle is not cleared ; 0x4546a0-0x4546a6
end
frame pop ebp; ret                                               ; 0x4546ab-0x4546ac
```
