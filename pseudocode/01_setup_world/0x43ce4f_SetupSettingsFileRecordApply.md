# 0x43ce4f SetupSettingsFileRecordApply
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43ce4f |
| Name | SetupSettingsFileRecordApply |
| Range | 0x43ce4f-0x43cfc9 378 sha256:c4ff0120a54aa1b16a76f85abc577d86a8f9c07e7df0a7ecda8fd4c37c1a382f |
| System | 1 |
| File | 01_setup_world/0x43ce4f_SetupSettingsFileRecordApply.md |
| Status | written |
| Build order | 1 |
| Tracker | 1304 |
| Rules | F29.2 |
| Arguments | stdcall ret 4; record:ptr@[ebp+8] (DEADLOCK.PRF record, 134 bytes, the buffer 0x4dd7f4 read by 0x43cfc9) |
| Returns | i32@eax 1 when the record was applied; 0 when its magic or version is wrong (the record is then refilled from the current settings by 0x43ccf8) |
| Reads | 0x47fb44:u32 settings file version (0x131); record+0x00:u32 magic "DEAD" (0x44414544); record+0x04:i16 version; record+0x06:i8 interface settings (+ 0x6 and + 0x8 to + 0x11; + 0x7 is not read); record+0x12:i8 16 message switches; record+0x22:i16 music volume; record+0x24:i16 sound volume; record+0x26:text player name (to its 0); record+0x5e:i8 tutorial done; record+0x5f:u8 map width; record+0x60:u8 map height; record+0x61:u8 5 terrain percentages; record+0x66:i8 player count; record+0x67:i8 City Centers to win; record+0x68:i8 Random Events; record+0x69:i8 Fast Production; record+0x6a:i8 computer skill; record+0x6b:i8 Auto End on; record+0x6c:i16 Auto End seconds; record+0x6e:i8 Last Player on; record+0x70:i16 Last Player seconds; record+0x72:i8 racial abilities; record+0x74:u8 territory size (low byte of the value written) |
| Writes | 0x4a1660 player name text (string copy, no length limit); 0x47fac4:u32 tutorial done; 0x47fb6a:u8 world width in cells; 0x47fb6b:u8 world height in cells; 0x47fb72:u8 territory size; 0x47fb48:u32 player count; 0x47fb4c:u32 City Centers to win; 0x47fb50:u32 Random Events option; 0x47fb54:u32 Fast Production option; 0x47fb58:u32 computer skill level; 0x47fb78:u32 Auto End timer on; 0x47fb7c:u32 Auto End seconds; 0x47fb80:u32 Last Player timer on; 0x47fb84:u32 Last Player seconds; 0x47fb88:u32 racial abilities option; 0x47facc:u32 Video Playback on; 0x47fad0:u32 Background Music on; 0x47fad4:u32 Sound Effects on; 0x47fad8:u32 Settlement Detail; 0x47fac8:u32 Force Small Sprites; 0x47fae0:u32 Use Large Cinematics; 0x47fae4:u32 setting of Personal Settings control 0x12; 0x47fae8:u32 Video Subtitles on; 0x47faec:u32 Balloon Help enabled; 0x47faf0:u32 View Stats Bar (bit 0); 0x47faf4:u32 isometric world view switch; 0x47fb3c:u32 music volume; 0x47fb40:u32 sound volume; 0x47fafc-0x47fb3c:u32 16 message switches; 0x47fb6d-0x47fb72:u8 terrain percents Oceans, Plains, Forests, Marshes, Mountains |
| Random | none |
| Calls | 0x43ccf8 SetupSettingsFileRecordFill |
| Called by | 0x43cfc9 SetupSettingsFileRead |
| Data | save_layout.json#settings_file |
| Tests |  |

## What it does

When the record starts with "DEAD" and its version 16-bit value equals 0x47fb44 (0x131), copies the player name and every saved setting into the program's settings, bytes and 16-bit values sign-extended to 32 bits (View Stats Bar keeps bit 0 only; width, height, territory size and terrain percentages stay bytes) and gives 1; otherwise refills the record from the current settings (0x43ccf8) and gives 0.

## How it is used

Called by the settings file reader 0x43cfc9, which ignores its result (it returns 1 even when this refuses, F29.2 .248312).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x43ce4f-0x43ce54
ptr record = argument 1     # DEADLOCK.PRF record (134 bytes, buffer 0x4dd7f4) ; 0x43ce55
if u32[record + 0] != 0x44414544 or sx16(i16[record + 4]) != u32[0x47fb44], go to refuse     # magic "DEAD"; version 0x131 ; 0x43ce58-0x43ce6e
text[0x4a1660] = text[record + 0x26]     # player name: inline string copy (scan for the 0, then copy 4 bytes at a time and the 0 to 3 left), the 0 included; no length limit ; 0x43ce74-0x43ce99
u32[0x47fac4] = sx8(i8[record + 0x5e])     # tutorial done       ; 0x43ce9b-0x43ce9f
u8[0x47fb6a] = u8[record + 0x5f]     # world width in cells     ; 0x43cea4-0x43cea7
u8[0x47fb6b] = u8[record + 0x60]     # world height in cells    ; 0x43ceac-0x43ceaf
u8[0x47fb72] = u8[record + 0x74]     # territory size: the low byte of the 16-bit value written ; 0x43ceb4-0x43ceb7
u32[0x47fb48] = sx8(i8[record + 0x66])     # player count       ; 0x43cebc-0x43cec0
u32[0x47fb4c] = sx8(i8[record + 0x67])     # City Centers to win ; 0x43cec5-0x43cec9
u32[0x47fb50] = sx8(i8[record + 0x68])     # Random Events      ; 0x43cece-0x43ced2
u32[0x47fb54] = sx8(i8[record + 0x69])     # Fast Production    ; 0x43ced7-0x43cedb
u32[0x47fb58] = sx8(i8[record + 0x6a])     # computer skill level ; 0x43cee0-0x43cee4
u32[0x47fb78] = sx8(i8[record + 0x6b])     # Auto End timer on  ; 0x43cee9-0x43ceed
u32[0x47fb7c] = sx16(i16[record + 0x6c])     # Auto End seconds ; 0x43cef2-0x43cef6
u32[0x47fb80] = sx8(i8[record + 0x6e])     # Last Player timer on ; 0x43cefb-0x43ceff
u32[0x47fb84] = sx16(i16[record + 0x70])     # Last Player seconds ; 0x43cf04-0x43cf08
u32[0x47fb88] = sx8(i8[record + 0x72])     # racial abilities option ; 0x43cf0d-0x43cf11
u32[0x47facc] = sx8(i8[record + 0x9])     # Video Playback      ; 0x43cf16-0x43cf1a
u32[0x47fad0] = sx8(i8[record + 0xa])     # Background Music    ; 0x43cf1f-0x43cf23
u32[0x47fad4] = sx8(i8[record + 0xb])     # Sound Effects       ; 0x43cf28-0x43cf2c
u32[0x47fad8] = sx8(i8[record + 0xc])     # Settlement Detail   ; 0x43cf31-0x43cf35
u32[0x47fac8] = sx8(i8[record + 0x8])     # Force Small Sprites ; 0x43cf3a-0x43cf3e
u32[0x47fae0] = sx8(i8[record + 0x6])     # Use Large Cinematics ; 0x43cf43-0x43cf47
u32[0x47fae4] = sx8(i8[record + 0xd])     # setting of Personal Settings control 0x12 ; 0x43cf4c-0x43cf50
u32[0x47fae8] = sx8(i8[record + 0xe])     # Video Subtitles     ; 0x43cf55-0x43cf59
u32[0x47faec] = sx8(i8[record + 0xf])     # Balloon Help        ; 0x43cf5e-0x43cf62
u32[0x47faf0] = zx8(u8[record + 0x10]) & 1     # View Stats Bar, bit 0 only; the upper 24 bits are cleared by the and ; 0x43cf67-0x43cf6d
u32[0x47faf4] = sx8(i8[record + 0x11])     # isometric world view switch ; 0x43cf72-0x43cf76
u32[0x47fb3c] = sx16(i16[record + 0x22])     # music volume     ; 0x43cf7b-0x43cf7f
u32[0x47fb40] = sx16(i16[record + 0x24])     # sound volume     ; 0x43cf84-0x43cf88
i32 index = 0                                                    ; 0x43cf8d
while index < 16 (signed)     # tested at the end of each pass; the first pass always runs ; 0x43cf9c-0x43cf9f
{
    u32[0x47fafc + index * 4] = sx8(i8[record + 0x12 + index])     # message switch ; 0x43cf8f-0x43cf94
    index = index + 1                                            ; 0x43cf9b
}
index = 0                                                        ; 0x43cfa1
while index < 5 (signed)     # tested at the end of each pass; the first pass always runs ; 0x43cfae-0x43cfb1
{
    u8[0x47fb6d + index] = u8[record + 0x61 + index]     # terrain percents Oceans, Plains, Forests, Marshes, Mountains ; 0x43cfa3-0x43cfa7
    index = index + 1                                            ; 0x43cfad
}
return 1     # jumps to the frame exit                           ; 0x43cfb3-0x43cfb8
refuse: call 0x43ccf8(record)     # refill the record from the current settings; stdcall ret 4 ; 0x43cfba-0x43cfbb
return 0                                                         ; 0x43cfc0
frame pop edi; pop esi; pop ebx; pop ebp; ret 4                  ; 0x43cfc2-0x43cfc6
```
