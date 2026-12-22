# 0x440730 GameCdFolderFind
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x440730 |
| Name | GameCdFolderFind |
| Range | 0x440730-0x440808 216 + 0x44084c-0x440850 4 + 0x440865-0x440878 19 sha256:f466a9dd1721fb4e329623d4e3efed4fbe31aae390dbcf4bafb2c79854c9640c |
| System | 13 |
| File | 13_interface/0x440730_GameCdFolderFind.md |
| Status | written |
| Build order | 0 |
| Tracker | 1376;160 |
| Rules | UI U1.1; Appendix: Developer labels |
| Arguments | cdecl; none |
| Returns | i32@eax 1 always (the main routine asks for the CD only on 0) |
| Reads | none besides the texts named in Writes |
| Writes | 0x47fc7c:u8 first letter of the drive root text 'C:\' ('C' again; the text is then copied); 0x47fc6c:u32 first 4 bytes of the path 'C:\DEADLOCK.TXT' (a dot, two backslashes and D); 0x47fc5c:u32 first 4 bytes of the path 'C:\DEADLOCK.DPE' (the same bytes; the path is then searched for); 0x47fa70:u32 hard-disk copy found (1 or 0); 0x47fa94:u32 CD folder known (1 when found); 0x4dd938:text CD folder ('C:\', only when found); 0x479338:u32 version limits routine (0x42fdf4, the full version) |
| Random | none |
| Calls | 0x465869; 0x465815; 0x465911; 0x4658ff; 0x4658e7 |
| Called by | 0x442dd1 MainRoutineAndTurnLoop |
| Data | strings.json#tables.code_literals |
| Tests |  |

## What it does

The search for the game CD, cut down by the GOG patch: it looks for DEADLOCK.DPE in the current folder only and, when the file is there, records a hard-disk copy (0x47fa70) and makes C:\ the CD folder (0x4dd938, 0x47fa94). It always selects the full version (0x479338 = 0x42fdf4) and returns 1.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x148; push ebx; push esi; push edi     # 0x140 bytes at [ebp - 0x148] for the found-file record ; 0x440730-0x44073b
ptr drive_root_text = 0x47fc7c     # "C:\" in the file ; 0x44073c
u32 unused_local = 0     # local [ebp - 8], never read ; 0x440741-0x440743
SetErrorMode 0x465869(1)     # 1 = a critical error, such as an empty drive, is not shown in a Windows box ; 0x440746-0x440748
u32 drive_mask = GetLogicalDrives 0x465815()     # one bit per drive letter; local [ebp - 4] ; 0x44074d-0x440752
i32 drive_index = 2     # drive C only: this exe has no loop over the drives ; 0x440755
u8 drive_letter = trunc8(drive_index + 0x41)     # 0x43, "C" ; 0x44075a-0x44075c
u8[drive_root_text] = drive_letter     # writes 0x47fc7c ; 0x44075e
if drive_mask == 0     # GetLogicalDrives failed ; 0x440760-0x440764
    # The jump goes to 0x440865, which is now inside the GOG patch's own jump instruction at 0x440862: its two last bytes, both 0, run as the addition below.
    u8[0x43] = trunc8(u8[0x43] + 0x43)     # eax still holds 0x43, used here as an address: the write is an access violation and ends the program ; 0x440865
    # ten no-operation instructions, then the frame exit ; 0x440867-0x440870
end
u32 drive_bit = 1 << drive_index     # 4, tested by itself and not against drive_mask; the jump to 0x440865 when it is 0 is never taken ; 0x44076a-0x440775
GetDriveTypeA 0x465911(drive_root_text)     # the result is not used ; 0x44077b-0x44077c
u32[0x47fc6c] = 0x445c5c2e     # the bytes . \ \ D over the first 4 bytes of "C:\DEADLOCK.TXT", which becomes .\\DEADLOCK.TXT with two backslashes ; 0x440781
u32[0x47fc5c] = 0x445c5c2e     # "C:\DEADLOCK.DPE" becomes .\\DEADLOCK.DPE with two backslashes ; 0x44078b
# three no-operation instructions left by the GOG patch ; 0x440795-0x440797
ptr search = FindFirstFileA 0x4658ff(0x47fc5c, address of found_file)     # is DEADLOCK.DPE in the current folder? found_file is the buffer at [ebp - 0x148], never read ; 0x440798-0x4407a9
if search != -1     # found ; 0x4407ab-0x4407ae
    u32[0x47fa70] hard_disk_copy_found = 1 ; 0x4407b0
    FindClose 0x4658e7(search) ; 0x4407ba-0x4407bb
    copy the text at drive_root_text ("C:\", up to and including its ending 0 byte) to 0x4dd938 cd_folder     # written inline: the length by a byte scan, then 4 bytes at a time and the rest by bytes ; 0x4407c0-0x4407e3
    u32[0x47fa94] cd_folder_known = 1 ; 0x4407e4-0x4407ee
else
    u32[0x47fa70] hard_disk_copy_found = 0     # 0x47fa94 and the CD folder are left as they are ; 0x4407f0-0x4407f2
end
u32[0x479338] version_limits_routine = 0x42fdf4     # VersionLimitFullGame: always the full version ; 0x4407fc
return 1 ; 0x4407f7, 0x440806
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret ; 0x440871-0x440877
```
