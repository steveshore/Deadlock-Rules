# 0x43834f SavedGameFileNameDialog
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43834f |
| Name | SavedGameFileNameDialog |
| Range | 0x43834f-0x43846e 287 sha256:817fe29fd3d6a892ba678094aff1b74ba291959a526e25fc9a9322ca51453f32 |
| System | 16 |
| File | 16_files/0x43834f_SavedGameFileNameDialog.md |
| Status | written |
| Build order | 0 |
| Tracker | 1205 |
| Rules | Appendix: Save file layout; F37.4 |
| Arguments | stdcall ret 4; is_save:i32@[ebp+8] (1 = save dialog GetSaveFileNameA, 0 = load dialog GetOpenFileNameA) |
| Returns | ptr@eax 0x4d2ae0 the full path chosen; 0 when the dialog is canceled or fails |
| Reads | 0x4dd8c4:u32 main window; 0x4dd920:u32 local player (never-reached block); 0x4ed50e:i8 player records + 2 race, records of 0x25e bytes (never-reached block); 0x4ed500:u32 turn number (never-reached block); 0x4d2ae0 file name text (never-reached block) |
| Writes | 0x4d2ae0:u8 file name buffer, 0x118 bytes (first byte set to 0; Windows writes the chosen path); 0x4d2bf8 file title buffer, 0x118 bytes ('*.sav' copied in; Windows writes the bare name; read by nothing) |
| Random | none |
| Calls | 0x461e8c; 0x45f37c; 0x45f34c; 0x465b87; 0x465b8d |
| Called by | 0x410651 NetworkLoadSavedGamePickSendAndLoad; 0x43846e SavedGameFileWrite; 0x4387fc LoadGameCommand |
| Data | none |
| Tests |  |

## What it does

Opens the Windows file dialog for a save file (GetSaveFileNameA when is_save is not 0, else GetOpenFileNameA), owned by the main window, filter Deadlock Saved Games (*.SAV) and All Files, default extension SAV, flags overwrite prompt and no change of folder, with an empty name and '*.sav' in the title buffer; gives the name buffer 0x4d2ae0 when a file is chosen, else 0. The block that would offer a name built from the local colony's short race name and the turn number ('%s%03d' plus '.SAV') never runs: the test at 0x43835b jumps past it both when is_save is 0 and when it is not.

## How it is used

Called with 1 by the save 0x43846e when it has no name, and with 0 by the Load Game command 0x4387fc and the network load sender 0x410651.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x4c; push ebx; push esi; push edi     # 0x4c bytes of locals: ofn, the OPENFILENAMEA record at ebp-0x4c ; 0x43834f-0x438357
i32 is_save = argument 1     # 1 = save (GetSaveFileNameA), 0 = load (GetOpenFileNameA) ; 0x438358
if is_save == 0, go to title_pattern                             ; 0x43835b-0x43835d
if is_save != 0, go to title_pattern     # with the line above, taken for every value: the block below never runs ; 0x43835f-0x438361
# never reached: a name offered from the local colony's short race name and the turn number
call 0x461e8c(0x4d2ae0, 0x47d4a7 "%s%03d", 0x4a17c5 + sx8(i8[0x4ed50e + u32[0x4dd920] * 0x25e]) * 6, u32[0x4ed500])     # C runtime sprintf (cdecl) into the name buffer; short race names 6 bytes each ('ChCht', ...); local player's record + 2 race; turn number; products keep the low 32 bits ; 0x438363-0x438396
text[0x4d2bf8] = text[0x4d2ae0]     # inline string copy (repne scasb, rep movsd, rep movsb), the 0 included; esi and edi swapped by xchg; eax = 0x4d2bf8, not used ; 0x438399-0x4383be
call 0x45f37c(0x4d2ae0, 0x47d4ae ".SAV")     # C runtime strcat (cdecl) ; 0x4383c0-0x4383cf
go to dialog                                                     ; 0x4383d2
title_pattern: text[0x4d2bf8] = text[0x47d4b3 "*.sav"]     # 6 bytes with the 0, one 4-byte and one 2-byte move; eax = 0x4d2bf8, not used ; 0x4383d4-0x4383e1
dialog: call 0x45f34c(address of ofn, 0, 0x4c)     # C runtime memset (cdecl): the OPENFILENAMEA record to 0 ; 0x4383e3-0x4383f0
u8[0x4d2ae0] = 0     # file name buffer emptied: no name is offered ; 0x4383f3
u32[ofn + 0x00] = 0x4c     # lStructSize; ebp-0x4c             ; 0x4383fa
u32[ofn + 0x04] = u32[0x4dd8c4]     # hwndOwner: the main window; ebp-0x48 ; 0x438401-0x438406
u32[ofn + 0x0c] = 0x4a178c     # lpstrFilter 'Deadlock Saved Games (*.SAV)', '*.SAV', 'All Files (*.*)', '*.*'; ebp-0x40 ; 0x438409
u32[ofn + 0x1c] = 0x4d2ae0     # lpstrFile, the name buffer; ebp-0x30 ; 0x438410
u32[ofn + 0x20] = 0x118     # nMaxFile 280; ebp-0x2c           ; 0x438417
u32[ofn + 0x24] = 0x4d2bf8     # lpstrFileTitle, the title buffer; ebp-0x28 ; 0x43841e
u32[ofn + 0x28] = 0x118     # nMaxFileTitle 280; ebp-0x24      ; 0x438425
u32[ofn + 0x34] = 0xa     # Flags: OFN_OVERWRITEPROMPT 2 + OFN_NOCHANGEDIR 8; ebp-0x18 ; 0x43842c
u32[ofn + 0x3c] = 0x47d4af     # lpstrDefExt 'SAV'; ebp-0x10    ; 0x438433
if is_save != 0                                                  ; 0x43843a-0x43843c
{
    i32 chosen = GetSaveFileNameA 0x465b87(address of ofn)     # COMDLG32 import stub; stdcall ; 0x43843e-0x438442
    if chosen == 0, return 0     # canceled or failed; jumps to the frame exit ; 0x438447-0x43844d
}
else
{
    i32 chosen = GetOpenFileNameA 0x465b8d(address of ofn)     # COMDLG32 import stub; stdcall ; 0x43844f-0x438453
    if chosen == 0, return 0     # canceled or failed; jumps to the frame exit ; 0x438458-0x43845e
}
return 0x4d2ae0     # the full path chosen                      ; 0x438460
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4    ; 0x438465-0x43846b
```
