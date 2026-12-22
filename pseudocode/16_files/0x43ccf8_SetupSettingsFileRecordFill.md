# 0x43ccf8 SetupSettingsFileRecordFill
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43ccf8 |
| Name | SetupSettingsFileRecordFill |
| Range | 0x43ccf8-0x43ce4f 343 sha256:a1f28ccdff484533f5fc57f44895122ff396f58b248f60640708d01c29556b13 |
| System | 16 |
| File | 16_files/0x43ccf8_SetupSettingsFileRecordFill.md |
| Status | written |
| Build order | 0 |
| Tracker | 1303 |
| Rules | F29.2 |
| Arguments | stdcall ret 4; record:ptr@[ebp+8] (DEADLOCK.PRF record, 134 bytes, the buffer 0x4dd7f4) |
| Returns | none |
| Reads | 0x47fb44:u16 settings file version (0x131); 0x4a1660 player name text (to its 0); 0x47fac4:u8 tutorial done; 0x47fb60 world settings base, 20 bytes; 0x47fb6a:u8 world width in cells; 0x47fb6b:u8 world height in cells; 0x47fb6d-0x47fb72:u8 terrain percents Oceans, Plains, Forests, Marshes, Mountains; 0x47fb72:i8 territory size; 0x47fb48:u8 player count; 0x47fb4c:u8 City Centers to win; 0x47fb50:u8 Random Events option; 0x47fb54:u8 Fast Production option; 0x47fb58:u8 computer skill level; 0x47fb78:u8 Auto End timer on; 0x47fb7c:u16 Auto End seconds; 0x47fb80:u8 Last Player timer on; 0x47fb84:u16 Last Player seconds; 0x47fb88:u8 racial abilities option; 0x47facc:u8 Video Playback on; 0x47fad0:u8 Background Music on; 0x47fad4:u8 Sound Effects on; 0x47fad8:u8 Settlement Detail; 0x47fac8:u8 Force Small Sprites; 0x47fadc:u8 Use Enlarged Talking Heads; 0x47fae0:u8 Use Large Cinematics; 0x47fae4:u8 setting of Personal Settings control 0x12; 0x47fae8:u8 Video Subtitles on; 0x47faec:u8 Balloon Help enabled; 0x47faf0:u8 View Stats Bar (bit 0); 0x47faf4:u8 isometric world view switch; 0x47fafc-0x47fb3c:u8 16 message switches (low byte of each 32-bit switch); 0x47fb3c:u16 music volume; 0x47fb40:u16 sound volume |
| Writes | record+0x00:u32 magic "DEAD" (0x44414544); record+0x04:u16 version; record+0x06:u8 interface settings (12 bytes, + 0x6 to + 0x11); record+0x12:u8 16 message switches; record+0x22:u16 music volume; record+0x24:u16 sound volume; record+0x26:text player name (string copy, the 0 included, no length limit); record+0x5e:u8 tutorial done; record+0x5f:u8 map width; record+0x60:u8 map height; record+0x61:u8 5 terrain percentages; record+0x66:u8 player count; record+0x67:u8 City Centers to win; record+0x68:u8 Random Events; record+0x69:u8 Fast Production; record+0x6a:u8 computer skill; record+0x6b:u8 Auto End on; record+0x6c:u16 Auto End seconds; record+0x6e:u8 Last Player on; record+0x70:u16 Last Player seconds; record+0x72:u8 racial abilities; record+0x74:u16 territory size (sign-extended byte) |
| Random | none |
| Calls | none |
| Called by | 0x43ce4f SetupSettingsFileRecordApply; 0x43cfc9 SetupSettingsFileRead; 0x43d049 SetupSettingsFileWrite |
| Data | save_layout.json#settings_file |
| Tests |  |

## What it does

Fills the DEADLOCK.PRF record from the current settings: magic "DEAD", the version 16-bit value 0x131, the player name, the low byte (or lower 16 bits for the volumes, timer seconds and version) of each option, View Stats Bar bit 0 only, the world width, height, five terrain percentages and the territory size (sign-extended to a 16-bit value). Bytes +0x6f, +0x73 and +0x76 to +0x85 are not written.

## How it is used

Called by the settings file writer 0x43d049 before it writes the record, by the reader 0x43cfc9 when DEADLOCK.PRF cannot be opened (a short file or one without 'DEAD' is left as read), and by SetupSettingsFileRecordApply 0x43ce4f when the version is wrong; all pass the buffer 0x4dd7f4.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x43ccf8-0x43ccfd
ptr record = argument 1     # DEADLOCK.PRF record, 134 bytes (the buffer 0x4dd7f4) ; 0x43ccfe
ptr world_settings = 0x47fb60     # the 20 world-setting bytes   ; 0x43cd01
u32[record + 0x00] = 0x44414544     # magic "DEAD"               ; 0x43cd06
u16[record + 0x04] = u16[0x47fb44]     # settings file version 0x131 ; 0x43cd0c-0x43cd12
text[record + 0x26] = text[0x4a1660]     # player name: inline string copy (repne scasb, rep movsd, rep movsb), the 0 included; no length limit; world_settings saved and restored around it with push and pop esi ; 0x43cd16-0x43cd3e
u8[record + 0x5e] = u8[0x47fac4]     # tutorial done             ; 0x43cd3f-0x43cd44
u8[record + 0x5f] = u8[world_settings + 0xa]     # world width in cells, 0x47fb6a ; 0x43cd47-0x43cd4a
u8[record + 0x60] = u8[world_settings + 0xb]     # world height in cells, 0x47fb6b ; 0x43cd4d-0x43cd50
u16[record + 0x74] = trunc16(sx8(i8[world_settings + 0x12]))     # territory size 0x47fb72, sign-extended to a 16-bit value ; 0x43cd53-0x43cd57
u8[record + 0x66] = u8[0x47fb48]     # player count              ; 0x43cd5b-0x43cd60
u8[record + 0x67] = u8[0x47fb4c]     # City Centers to win       ; 0x43cd63-0x43cd68
u8[record + 0x68] = u8[0x47fb50]     # Random Events option      ; 0x43cd6b-0x43cd70
u8[record + 0x69] = u8[0x47fb54]     # Fast Production option    ; 0x43cd73-0x43cd78
u8[record + 0x6a] = u8[0x47fb58]     # computer skill level      ; 0x43cd7b-0x43cd80
u8[record + 0x6b] = u8[0x47fb78]     # Auto End timer on         ; 0x43cd83-0x43cd88
u16[record + 0x6c] = u16[0x47fb7c]     # Auto End seconds        ; 0x43cd8b-0x43cd91
u8[record + 0x6e] = u8[0x47fb80]     # Last Player timer on      ; 0x43cd95-0x43cd9a
u16[record + 0x70] = u16[0x47fb84]     # Last Player seconds     ; 0x43cd9d-0x43cda3
u8[record + 0x72] = u8[0x47fb88]     # racial abilities option   ; 0x43cda7-0x43cdac
u8[record + 0x09] = u8[0x47facc]     # Video Playback on         ; 0x43cdaf-0x43cdb4
u8[record + 0x0a] = u8[0x47fad0]     # Background Music on       ; 0x43cdb7-0x43cdbc
u8[record + 0x0b] = u8[0x47fad4]     # Sound Effects on          ; 0x43cdbf-0x43cdc4
u8[record + 0x0c] = u8[0x47fad8]     # Settlement Detail         ; 0x43cdc7-0x43cdcc
u8[record + 0x08] = u8[0x47fac8]     # Force Small Sprites       ; 0x43cdcf-0x43cdd4
u8[record + 0x07] = u8[0x47fadc]     # Use Enlarged Talking Heads (never read back) ; 0x43cdd7-0x43cddc
u8[record + 0x06] = u8[0x47fae0]     # Use Large Cinematics      ; 0x43cddf-0x43cde4
u8[record + 0x0d] = u8[0x47fae4]     # setting of Personal Settings control 0x12 ; 0x43cde7-0x43cdec
u8[record + 0x0e] = u8[0x47fae8]     # Video Subtitles on        ; 0x43cdef-0x43cdf4
u8[record + 0x0f] = u8[0x47faec]     # Balloon Help enabled      ; 0x43cdf7-0x43cdfc
u8[record + 0x10] = u8[0x47faf0] & 1     # View Stats Bar, bit 0 only ; 0x43cdff-0x43ce06
u8[record + 0x11] = u8[0x47faf4]     # isometric world view switch ; 0x43ce09-0x43ce0e
u16[record + 0x22] = u16[0x47fb3c]     # music volume            ; 0x43ce11-0x43ce17
u16[record + 0x24] = u16[0x47fb40]     # sound volume            ; 0x43ce1b-0x43ce21
i32 index = 0                                                    ; 0x43ce25
while index < 16 (signed)     # tested at the end of each pass; the first pass always runs ; 0x43ce33-0x43ce36
{
    u8[record + 0x12 + index] = u8[0x47fafc + index * 4]     # message switch: the low byte of each 32-bit switch ; 0x43ce27-0x43ce2e
    index = index + 1                                            ; 0x43ce32
}
index = 0                                                        ; 0x43ce38
while index < 5 (signed)     # tested at the end of each pass; the first pass always runs ; 0x43ce43-0x43ce46
{
    u8[record + 0x61 + index] = u8[world_settings + 0xd + index]     # terrain percents Oceans, Plains, Forests, Marshes, Mountains, 0x47fb6d-0x47fb71 ; 0x43ce3a-0x43ce3e
    index = index + 1                                            ; 0x43ce42
}
frame pop edi; pop esi; pop ebx; pop ebp; ret 4                  ; 0x43ce48-0x43ce4c
```
