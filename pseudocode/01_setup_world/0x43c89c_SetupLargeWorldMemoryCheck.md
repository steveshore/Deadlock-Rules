# 0x43c89c SetupLargeWorldMemoryCheck
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43c89c |
| Name | SetupLargeWorldMemoryCheck |
| Range | 0x43c89c-0x43c940 164 sha256:d86d71836e848892869cd5501a7da8742dddc52ac7c7ab9bc0d790ea812b6d05 |
| System | 1 |
| File | 01_setup_world/0x43c89c_SetupLargeWorldMemoryCheck.md |
| Status | written |
| Build order | 1 |
| Tracker | 1298 |
| Rules | F29.3 |
| Arguments | cdecl, none |
| Returns | i32@eax 0 when the player answers Yes (go back for a smaller world); 1 when there is enough memory, the world has 900 cells or fewer, or the answer is not 1 |
| Reads | 0x4b4cac:u32 MPLAYER mode; 0x47fabc:u32 TEN mode; 0x47fb6a:i8 world width in cells; 0x47fb6b:i8 world height in cells; 0x4a16a0:ptr text "Possible memory shortage" (message box title); 0x4a16a4:ptr text "This machine has %d megabytes of memory. ... Would you like to go back to select a game with a smaller world?"; 0x481adc:ptr frame record 0 of the 64 x 64 frame table of sprite group 014 (the message box picture, passed on); memory_status at [ebp-0x20]+8:u32 total physical memory in bytes (filled by GlobalMemoryStatus) |
| Writes | none |
| Random | none |
| Calls | 0x4658d5; 0x461e8c; 0x45a5fc MessageBoxShow |
| Called by | 0x43d7fc SetupPlanetTypeDialogRun; 0x43d8e4 SetupWorldCreationDialogRun; 0x459d68 SetupJoinNetworkGameDialogProcedure |
| Data | strings.json#tables.string_pointers |
| Tests |  |

## What it does

Works out the megabytes of physical memory as (total bytes >> 20) + 1; when that is below 12 (20 with MPLAYER or TEN mode) and the world has more than 900 cells (width x height), shows the Yes / No message box "Possible memory shortage" with that number and gives 0 when it returns 1 (Yes), else 1.

## How it is used

Called when Planet Type (0x43d7fc) or World Creation (0x43d8e4) is accepted, and by the Join Network Game dialog 0x459d68; 0 keeps the player on that screen to choose a smaller world (F29.3 .423207).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x420; push ebx           ; 0x43c89c-0x43c8a5
i32 limit_megabytes = 8                                          ; 0x43c8a6
if u32[0x4b4cac] == 0 and u32[0x47fabc] == 0     # neither MPLAYER mode nor TEN mode ; 0x43c8ab-0x43c8bb
{
    limit_megabytes = limit_megabytes - 8                        ; 0x43c8bd
}
u32[ebp - 0x20] = 0x20     # length of the MEMORYSTATUS record memory_status at [ebp - 0x20] ; 0x43c8c0
GlobalMemoryStatus 0x4658d5(address of memory_status)            ; 0x43c8c7-0x43c8cb
i32 megabytes = (u32[ebp - 0x18] >> 20) + 1     # memory_status total physical memory in bytes, in megabytes; shift unsigned, rounds down ; 0x43c8d0-0x43c8d6
limit_megabytes = limit_megabytes + 12     # 12, or 20 with MPLAYER or TEN ; 0x43c8d7
if megabytes >= limit_megabytes (signed)                         ; 0x43c8da-0x43c8dc
{
    return 1     # enough memory: jumps to set_one               ; 0x43c936
}
if sx8(i8[0x47fb6a]) * sx8(i8[0x47fb6b]) <= 900 (signed)     # world width x height in cells; low 32 bits kept ; 0x43c8de-0x43c8f5
{
    return 1     # small world: jumps to set_one                 ; 0x43c936
}
call 0x461e8c(text at ebp - 0x420, u32[0x4a16a4] "This machine has %d megabytes of memory. ... Would you like to go back to select a game with a smaller world?", megabytes)     # sprintf; cdecl, caller removes 12 bytes ; 0x43c8f7-0x43c90a
i32 answer = MessageBoxShow 0x45a5fc(u32[0x4a16a0] "Possible memory shortage", text at ebp - 0x420, 0x18, 0, 0x481adc)     # message box, style 0x18 the Yes / No box; picture frame record 0 of table 0x481adc ; 0x43c90d-0x43c923
if answer - 1 == 0     # Yes: go back                        ; 0x43c928-0x43c929
{
    return 0     # jumps to the frame exit                       ; 0x43c92b-0x43c92d
}
return 1     # jumps to the frame exit                           ; 0x43c92f-0x43c934
frame pop ebx; mov esp, ebp; pop ebp; ret                        ; 0x43c93b-0x43c93f
```
