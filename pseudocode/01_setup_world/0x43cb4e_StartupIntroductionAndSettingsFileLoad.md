# 0x43cb4e StartupIntroductionAndSettingsFileLoad
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43cb4e |
| Name | StartupIntroductionAndSettingsFileLoad |
| Range | 0x43cb4e-0x43cc73 293 sha256:d060e0b22fe18cdf136a87da5cad26cc65596ebbab2aa0f23fdc972e5ecbab30 |
| System | 1 |
| File | 01_setup_world/0x43cb4e_StartupIntroductionAndSettingsFileLoad.md |
| Status | written |
| Build order | 10 |
| Tracker | 1301;163 |
| Rules | F29.2; F37.10; UI U1.1 |
| Arguments | cdecl; none |
| Returns | i32@eax always 0 (the main routine 0x442dd1 returns -4 when it is not 0, which never happens) |
| Reads | 0x47f40a:text "MISC\INTRO1L" (13 bytes copied); 0x47f417:text "MISC\INTRO2L" (13 bytes copied); 0x47fae0:u32 Use Large Cinematics; 0x4b4cac:u32 MPLAYER mode; 0x47fabc:u32 TEN mode; 0x47fb44:i32 settings file version (0x131); 0x4a1a54:ptr version text format ("DEADLOCK v%d.%d%d"); 0x4a1a58:ptr trademark and copyright text; 0x48432c:address version still frame list (passed as a number); 0x4b06c8:address version still palette table (passed as a number); 0x484cec:address trademark still frame list (passed as a number); 0x4b0a78:address trademark still palette table (passed as a number); 0x4dd8fc:u32 screen font (1 when the screen is 1,000 pixels wide or more) |
| Writes | 0x47fa8c:u32 wait-for-key flag (set to 0) |
| Random | none |
| Calls | 0x45424f VideoPaletteRangeSet; 0x43cfc9 SetupSettingsFileRead; 0x44fa8b FontSelect; 0x454402 MoviePopUpClipPlayAndWait; 0x461e8c; 0x43ca91 StillPictureShowUntilTimeOrKey |
| Called by | 0x442dd1 MainRoutineAndTurnLoop |
| Data | audio_video.json#tables.video_calls; audio_video.json#tables.video_rules; strings.json#tables.string_pointers; strings.json#tables.code_literals; save_layout.json#settings_file |
| Tests |  |

## What it does

Main-routine call 13 (UI U1.1): sets the movie palette range to entries 10 to 245, reads DEADLOCK.PRF (0x43cfc9, F29.2), selects font 0, and unless the game was launched from MPLAYER or TEN plays MISC\INTRO1L then MISC\INTRO2L (H instead of L when Use Large Cinematics is on), showing the still "DEADLOCK v1.31" (from 0x47fb44) for 3,000 milliseconds between them only when the first video could not start. Last it shows the trademark and copyright still for 7,000 milliseconds, goes back to the screen font, clears 0x47fa8c, sets the movie palette range back to 80 to 143 and returns 0.

## How it is used

Draw order: the routine draws nothing itself; its callee 0x454402 (the two videos) can reach FirstGeneratorNext 0x440696 through 0x454266, 0x453aab, 0x4539a6 and 0x42aaa3 (a looping clip with situation 0x4a7610 = 8); the introduction videos never take that path, since the idle-clip pick runs only for the advisor box window 0x4a75f8 (0x453a21) and they play in the window 0x4a75fc (spec .276379). Each still or video ends early on a key or left click.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x120; push esi; push edi     # locals: 0x120 bytes ; 0x43cb4e-0x43cb58
VideoPaletteRangeSet 0x45424f(10, 236)     # movie palette range: entries 10 to 245 (0x4a7608, 0x4a760c) ; 0x43cb59-0x43cb60
u8 intro1_name[16] at [ebp - 0x10] = the 13 bytes "MISC\INTRO1L" and its 0 from 0x47f40a     # 3 x 4 bytes (rep movsd), then 1 byte (movsb) ; 0x43cb65-0x43cb74
u8 intro2_name[16] at [ebp - 0x20] = the 13 bytes "MISC\INTRO2L" and its 0 from 0x47f417     # 3 x 4 bytes (rep movsd), then 1 byte (movsb) ; 0x43cb75-0x43cb84
call 0x43cfc9()     # read DEADLOCK.PRF (F29.2); the result is not used ; 0x43cb85
if u32[0x47fae0] use_large_cinematics != 0                   ; 0x43cb8a-0x43cb91
    intro1_name[11] = 0x48     # 'L' becomes 'H': MISC\INTRO1H ; 0x43cb93
    intro2_name[11] = 0x48     # MISC\INTRO2H                ; 0x43cb97
end
FontSelect 0x44fa8b(0)     # select font 0 ; 0x43cb9b-0x43cb9d
if u32[0x4b4cac] mplayer_mode == 0 and u32[0x47fabc] ten_mode == 0     # no videos after a MPLAYER or TEN launch ; 0x43cba2-0x43cbb2
    u32 intro1_started = MoviePopUpClipPlayAndWait 0x454402(intro1_name, 0, 0)     # plays MISC\INTRO1x.SMK; 0 when it could not start ; 0x43cbb4-0x43cbbc
    if intro1_started == 0                                   ; 0x43cbc1-0x43cbc3
        # u8 text[256] at [ebp - 0x120]: the text buffer, also used for the trademark text below
        i32 version_last = i32[0x47fb44] settings_file_version & 0xf     # 0x131: 1 ; 0x43cbc5-0x43cbca
        i32 version_middle = (i32[0x47fb44] settings_file_version >> 4) & 0xf     # signed shift; 0x131: 3 ; 0x43cbce-0x43cbd6
        i32 version_major = i32[0x47fb44] settings_file_version >> 8     # signed shift; 0x131: 1 ; 0x43cbda-0x43cbdf
        call 0x461e8c(text, u32[0x4a1a54] version_text_format, version_major, version_middle, version_last)     # sprintf "DEADLOCK v%d.%d%d": "DEADLOCK v1.31"; cdecl, 5 arguments removed ; 0x43cbcd, 0x43cbd9, 0x43cbe2-0x43cbf5
        StillPictureShowUntilTimeOrKey 0x43ca91(0x48432c version_still_frames, 0x4b06c8 version_still_palette, 3000, text)     # still picture with the text, 3,000 milliseconds or until a key or click ; 0x43cbf8-0x43cc0e
    end
    MoviePopUpClipPlayAndWait 0x454402(intro2_name, 0, 0)     # plays MISC\INTRO2x.SMK; the result is not used ; 0x43cc13-0x43cc1b
end
call 0x461e8c(text, u32[0x4a1a58] trademark_text)     # sprintf with the text as the format: "Deadlock and Accolade are trademarks of Accolade, Inc. ..."; cdecl, 2 arguments removed ; 0x43cc20-0x43cc32
StillPictureShowUntilTimeOrKey 0x43ca91(0x484cec trademark_still_frames, 0x4b0a78 trademark_still_palette, 7000, text)     # 7,000 milliseconds or until a key or click ; 0x43cc35-0x43cc4b
FontSelect 0x44fa8b(u32[0x4dd8fc] screen_font)     # back to the screen's font ; 0x43cc50-0x43cc56
u32[0x47fa8c] wait_for_key_flag = 0                          ; 0x43cc5b-0x43cc5d
VideoPaletteRangeSet 0x45424f(0x50, 0x40)     # movie palette range back: entries 80 to 143 ; 0x43cc62-0x43cc66
return 0                                                     ; 0x43cc6b
frame pop edi; pop esi; mov esp, ebp; pop ebp; ret           ; 0x43cc6d-0x43cc72
```
