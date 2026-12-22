# 0x43018d DebugLogGameSettingsWrite
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43018d |
| Name | DebugLogGameSettingsWrite |
| Range | 0x43018d-0x430287 250 sha256:e7f3ef5e9509679f86eeba6c95057509200b39f32f06935e7b68d01d6e69714f |
| System | 0 |
| File | 00_program/0x43018d_DebugLogGameSettingsWrite.md |
| Status | written |
| Build order | 1 |
| Tracker | 1024;176 |
| Rules | UI U6.6; Appendix: Developer labels |
| Arguments | cdecl; none |
| Returns | none (eax is left as the last call left it) |
| Reads | 0x47fb48:u32 player count; 0x47fb6a:i8 world width in cells; 0x47fb6b:i8 world height in cells; 0x47fb4c:u32 City Centers needed to win; 0x47fb5c:u32 computer flags; 0x47fa84:u32 low memory setting (lowMem); 0x47fa80:u32 small sprites setting (Small Spr.); 0x4dd928:u32 network game flag; 0x47fb54:u32 Fast Production option; 0x47fad0:u32 Background Music on; 0x47fad4:u32 Sound Effects on; 0x47facc:u32 Video Playback on; 0x4a1060:ptr text 'Yes'; 0x4a1064:ptr text 'No'; 0x47a254 the file name text 'DEBUG.TXT'; 0x47a28d the text 'a' (file mode: append); 0x47a29e the format text of the 13 lines (the three addresses are passed only) |
| Writes | the file DEBUG.TXT (13 lines added at its end) |
| Random | none |
| Calls | 0x46162c; 0x4333a0 HumanPlayersCount; 0x461658; 0x46130c |
| Called by | 0x442dd1 MainRoutineAndTurnLoop |
| Data | strings.json#tables.code_literals; strings.json#tables.one_character_texts; strings.json#tables.string_pointers |
| Tests |  |

## What it does

Adds the new game's settings to the end of DEBUG.TXT, one a line and without the 'Turn' prefix: Players, World W., World H., Humans, Cities, AI Flags (hexadecimal), then Yes or No for lowMem, Small Spr., netGame, Fast Prod, Music On, Sound On and Video On. When the file cannot be opened nothing is written.

## How it is used

Main routine call 26 (0x4430fe), once at the start of each new game.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                       ; 0x43018d-0x430190
ptr file = call 0x46162c(0x47a254 "DEBUG.TXT", 0x47a28d "a")     # C runtime fopen: append at the end; cdecl, the caller removes 8 bytes ; 0x430191-0x4301a3
if file != 0                                                 ; 0x4301a5-0x4301a7
    # each text below is u32[0x4a1060] "Yes" when the setting is not 0, else u32[0x4a1064] "No"
    ptr video_text = u32[0x4a1060] if u32[0x47facc] video_playback_on != 0, else u32[0x4a1064] ; 0x4301ad-0x4301c2
    ptr sound_text = u32[0x4a1060] if u32[0x47fad4] sound_effects_on != 0, else u32[0x4a1064] ; 0x4301c3-0x4301d8
    ptr music_text = u32[0x4a1060] if u32[0x47fad0] background_music_on != 0, else u32[0x4a1064] ; 0x4301d9-0x4301ee
    ptr fast_production_text = u32[0x4a1060] if u32[0x47fb54] fast_production != 0, else u32[0x4a1064] ; 0x4301ef-0x430204
    ptr network_game_text = u32[0x4a1060] if u32[0x4dd928] network_game != 0, else u32[0x4a1064] ; 0x430205-0x43021a
    ptr small_sprites_text = u32[0x4a1060] if u32[0x47fa80] small_sprites != 0, else u32[0x4a1064] ; 0x43021b-0x430230
    ptr low_memory_text = u32[0x4a1060] if u32[0x47fa84] low_memory != 0, else u32[0x4a1064] ; 0x430231-0x430246
    i32 humans = HumanPlayersCount 0x4333a0()                ; 0x430253
    # the format 0x47a29e: "Players\t: %d\nWorld W.\t: %d\nWorld H.\t: %d\nHumans\t\t: %d\nCities\t\t: %d\nAI Flags\t: %lX\nlowMem\t\t: %s\nSmall Spr.\t: %s\nnetGame\t: %s\nFast Prod\t: %s\nMusic On\t: %s\nSound On\t: %s\nVideo On\t: %s\n"
    call 0x461658(file, 0x47a29e, u32[0x47fb48] player_count, sx8(i8[0x47fb6a]) world_width, sx8(i8[0x47fb6b]) world_height, humans, u32[0x47fb4c] city_centers_to_win, u32[0x47fb5c] computer_flags, low_memory_text, small_sprites_text, network_game_text, fast_production_text, music_text, sound_text, video_text)     # C runtime fprintf; the computer flags in hexadecimal; cdecl, the caller removes 60 bytes ; 0x430247-0x43024d, 0x430258-0x43027a
    call 0x46130c(file)     # C runtime fclose; pop ecx removes the argument ; 0x43027d-0x430283
end
frame pop ebx; pop ebp; ret                                  ; 0x430284-0x430286
```
