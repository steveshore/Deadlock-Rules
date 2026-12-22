# 0x4303ce WindowsVersionReadAndDescribe
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4303ce |
| Name | WindowsVersionReadAndDescribe |
| Range | 0x4303ce-0x43042e 96 sha256:e4b5956dd16133a6e1cd1569457336b264d6e06f389f4992a4e49961d8b1a7c0 |
| System | 13 |
| File | 13_interface/0x4303ce_WindowsVersionReadAndDescribe.md |
| Status | written |
| Build order | 0 |
| Tracker | 1028 |
| Rules |  |
| Arguments | cdecl; none |
| Returns | ptr@eax 0x4d1d20, the version text |
| Reads | 0x4d1c80:u32 Windows version record + 0x4 major version; 0x4d1c84:u32 + 0x8 minor version; 0x4d1c88:u32 + 0xc build; 0x4d1c8c:u32 + 0x10 platform id (read back, always 1); 0x4d1c7c + 0x14 service text (the address is passed); 0x47a3a5 the text 'Windows 95?'; 0x47a3b1 the text 'Windows NT' (never used); 0x47a3bc the text '%s version %d.%d build %d / %s' (two lines) |
| Writes | 0x4d1c7c:u32 Windows version record + 0 its size (0x94); 0x4d1c7c-0x4d1d10 the Windows version record (filled by GetVersionExA); 0x4d1c8c:u32 platform id (then set to 1); 0x4d1d20 the version text |
| Random | none |
| Calls | 0x465887; 0x461e8c |
| Called by | 0x430477 SystemInformationDebugLogWrite; 0x447548 NetworkLibraryLoad; 0x44e1db SoundDriverLibraryLoadAndStart; 0x45458f VideoSmackerLibraryLoad |
| Data | strings.json#tables.code_literals |
| Tests |  |

## What it does

Fills the Windows version record 0x4d1c7c (GetVersionExA), then always sets its platform id to 1, the Windows 95 family. It writes 'Windows 95? version a.b build c' and the service text into 0x4d1d20 and returns that address.

## How it is used

The debug report 0x430477 uses the text; the network, sound driver and Smacker loaders (0x447548, 0x44e1db, 0x45458f) call it for the platform id 0x4d1c8c.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi             ; 0x4303ce-0x4303d2
ptr version_record = 0x4d1c7c     # Windows version record, 0x94 bytes: + 0 its size, + 4 major version, + 8 minor version, + 0xc build, + 0x10 platform, + 0x14 service text ; 0x4303d3
u32[version_record] = 0x94     # the size, which Windows requires ; 0x4303d8
GetVersionExA 0x465887(version_record)     # its result is not tested ; 0x4303de-0x4303df
u32[version_record + 0x10] = 1     # a change made to the finished program: the platform is always 1, the Windows 95 family; four empty instructions fill the rest of the replaced code ; 0x4303e4-0x4303ee
if u32[version_record + 0x10] == 1     # always true         ; 0x4303ef-0x4303f3
    ptr platform_name = 0x47a3a5 "Windows 95?"               ; 0x4303f5
end
if u32[version_record + 0x10] == 2     # never true          ; 0x4303fa-0x4303fe
    platform_name = 0x47a3b1 "Windows NT"                    ; 0x430400
end
call 0x461e8c(0x4d1d20, 0x47a3bc "%s version %d.%d build %d\n%s", platform_name, u32[version_record + 4], u32[version_record + 8], u32[version_record + 0xc], version_record + 0x14)     # C runtime sprintf into the version text; cdecl, the caller removes 28 bytes ; 0x430405-0x430422
return 0x4d1d20     # address of the version text            ; 0x430425
frame pop esi; pop ebx; pop ebp; ret                         ; 0x43042a-0x43042d
```
