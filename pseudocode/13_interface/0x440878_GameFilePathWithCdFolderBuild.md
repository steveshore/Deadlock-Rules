# 0x440878 GameFilePathWithCdFolderBuild
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x440878 |
| Name | GameFilePathWithCdFolderBuild |
| Range | 0x440878-0x4408e1 105 sha256:132721f66ee18077fb434e7609c9b8a792c9210e9f5e811fa794a6ff989450f2 |
| System | 13 |
| File | 13_interface/0x440878_GameFilePathWithCdFolderBuild.md |
| Status | written |
| Build order | 0 |
| Tracker | 1377 |
| Rules |  |
| Arguments | stdcall ret 0xc; name:ptr@[ebp+8] (file name, ending in a 0 byte); path:ptr@[ebp+0xc] (the caller's buffer for the path); length_limit:u32@[ebp+0x10] (most characters of the name to append; the callers pass 126, 127 or 255) |
| Returns | none (eax holds the path address from strncat; no caller uses it) |
| Reads | 0x47fa94:u32 CD folder known; 0x4dd938:text CD folder |
| Writes | path:text the path, ending in a 0 byte |
| Random | none |
| Calls | 0x46584b; 0x4658c9; 0x45f400 |
| Called by | 0x44e95a SoundEffectLoadIntoChannel; 0x44ef0a MusicTrackStart; 0x4539a6 VideoFrameStepAndMovieEnd; 0x453d2e VideoMovieOpen |
| Data | none |
| Tests |  |

## What it does

Builds the path used to open a game file: the name as it is when _lopen can open it; else, when a CD folder is known, the CD folder followed by the name, without checking that the file is there; else the name as it is.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi ; 0x440878-0x44087d
ptr path = argument 2     # the caller's buffer ; 0x44087e
ptr name = argument 1 ; 0x440881
u8[path] = 0     # empty text ; 0x440884
i32 file = _lopen 0x46584b(name, 0)     # 0 = open for reading ; 0x440887-0x44088f
if file != -1     # the name opens as it is ; 0x440891-0x440894
    _lclose 0x4658c9(file) ; 0x440896-0x44089c
else if u32[0x47fa94] cd_folder_known != 0 ; 0x44089e-0x4408a5
    copy the text at 0x4dd938 cd_folder, up to and including its ending 0 byte, to path     # written inline: the length by a byte scan, then 4 bytes at a time and the rest by bytes ; 0x4408a7-0x4408cc
end
call 0x45f400(path, name, argument 3)     # C runtime strncat: appends the name, at most argument 3 characters, and an ending 0 byte; the limit does not count the folder text; cdecl. Whether the file is in the CD folder is not checked ; 0x4408cd-0x4408d7
frame pop edi; pop esi; pop ebx; pop ebp; ret 0xc ; 0x4408da-0x4408de
```
