"""audio_video.py - write rewrite/data/audio_video.json from DEADLOCK.exe v1.31 (GOG).

Rewrite plan data file 14. Sound: the sound file table 0x4a0280 (88 names), the loop flags
0x4a03e0, the music file table 0x4a0438 (28 names), the four ambience lists 0x4a04c0-0x4a0640 and
the sound cells of the data section (0x4a00a0-0x4a0280, 0x4a04a8-0x4a04bf). Each table is read at
the address its readers in the code use; every instruction that the exe's base relocation table
marks as holding an address inside a table or a cell must be a listed reader, or the script stops.
The random-variant rule of the sound loader 0x44e95a is read from its instruction bytes.
Video: the clip table 0x4a7724, the clip ranges 0x47853c-0x478e8c, the race movie tables 0x4af1b4
and 0x4af2b0, the CD check movies 0x47933c; every call of the clip picker 0x42a970 and of the eight
movie players (pushes checked by their bytes), the video cells with every relocated holder, and the
video rules (each number read from its instruction; the hand-read routines checked by a SHA-256).

Usage (any Python 3.8+, no packages):
  python -I audio_video.py [--exe PATH] [--data DIR] [--out PATH]
  python -I audio_video.py --check [--spec PATH] [--ui PATH] [--audio PATH] [--game DIR]
Defaults: exe = the GOG install, game = the exe's folder, spec.txt and ui.txt = the Deadlock Tools
folder, audio = C:/Users/thest/Desktop/Deadlock Audio/audio.json, data = ../data (strings.json and
units.csv are read there), out = ../data/audio_video.json.
--check compares the file with the rules spec (Assets: audio), the UI doc (U11.3), audio.json and
the files in the game folder (WAV and MUSIC: every name the exe gives must exist, and every file
there must be named or listed in NOT_NAMED); for video also with Assets: Videos (the situation
tables, .276379-.278820, .247584, .122380) and UI U11.1, U11.4, .101182, .160143 and .277285: every
code address those give must be a pick, a player call, a video routine, a table, a cell or in
DOC_PLACED, and every pick must be named in both documents; it prints each difference; exit code 1 if any.
The sentences are matched by their wording, so a rewording there can break a check: fix the
script, not the documents. Every file is opened read only; the exe's SHA-256 must start c60867df.
"""
import argparse, csv, json, os, re, struct, sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from buildings import Exe, DEF_EXE, TOOLS                      # noqa: E402
from computer_players import fixups, dword_hits, routine_of    # noqa: E402

DEF_AUDIO = r"C:/Users/thest/Desktop/Deadlock Audio/audio.json"

SOUND_FILES = 0x4A0280      # 88 dwords: sound number -> file name
LOOP_FLAGS = 0x4A03E0       # 88 bytes
MUSIC_FILES = 0x4A0438      # 28 dwords: track -> file name
AMBIENCE = [0x4A04C0, 0x4A0540, 0x4A05C0, 0x4A0640]   # 32 signed dwords each
NAMES_END = 0x4A0D57        # 'WAIL32.DLL', the first text after the music names
N_SOUNDS, N_TRACKS, N_AMB = 88, 28, 32
SILENCE = -6000
CLIPS = 0x4A7724            # 1,464 x 8 bytes: w+0 play count, d+2 file name, w+6 transcript string
N_CLIPS = 1464
RACE_RANGES = 0x47853C      # 40 situations x 7 races x (first, last)
SK_RANGES = 0x478DFC        # 12 Skirineen situations x (first, last)
NA_RANGES = 0x478E5C        # 6 Oolan situations x (first, last)
RANGES_END = 0x478E8C       # next: two 12-byte zero records that 0x42ad8b and 0x42aefc copy into locals
N_SIT, N_SK, N_NA = 40, 12, 6
RACE_MOVIES = [0x4AF1B4, 0x4AF2B0]   # 7 pointers each, race order
CD_MOVIES, N_CD = 0x47933C, 13      # (name pointer, size)
HELP_TREE, N_HELP = 0x47D9A0, 216   # help entries, 28 bytes, clip w+6 (F37.3)
TUTORIAL, N_TUT = 0x499C3C, 52      # tutorial records, 10 bytes, clip w+6 (F37.12)
RACES = ["ChCh-t", "Cyth", "Human", "Maug", "Re'Lu", "Tarth", "Uva Mosk"]


def h(v):
    return "0x%x" % v


def u32(exe, a):
    return struct.unpack("<I", exe.read(a, 4))[0]


def need_bytes(exe, a, hexbytes, what):
    got = exe.read(a, len(hexbytes) // 2).hex()
    if got != hexbytes:
        raise SystemExit("%s at %s: bytes %s, expected %s" % (what, h(a), got, hexbytes))


# Readers: every relocated dword whose value is inside a table, by instruction address:
# (instruction, holder address, routine, what it does). The script stops on a holder not listed.
READERS = {
    "sound_files": [
        ("0x44e96c", 0x44E96F, "0x44e95a load a sound into a channel",
         "file of sound n: d[n*4 + 0x4a0280] (only when n >= 0; a negative n takes the name in the buffer 0x4a00e0)"),
        ("0x44e9e0", 0x44E9E2, "0x44e95a load a sound into a channel",
         "entry 51 (eye_a) in place of sound 24 when the 1-in-100 draw comes up (d[0x4a034c])"),
    ],
    "loop_flags": [
        ("0x44f308", 0x44F30A, "0x44f098 run the ambience slots",
         "b[n + 0x4a03e0] of the list entry n just drawn: 1 starts it at volume 0 (fade in), 0 at 100"),
        ("0x44f340", 0x44F342, "0x44f098 run the ambience slots",
         "the same flag: 1 sets the loop count 0x64 (100) and the slot state 2 (fading in), 0 the state 5 (playing once)"),
    ],
    "music_files": [
        ("0x44ef8d", 0x44EF90, "0x44ef0a start a music track",
         "file of track t: d[t*4 + 0x4a0438]; t from the picker 0x44f5a3"),
    ],
    "ambience_lists": [
        ("0x44f059", 0x44F05F, "0x44efd4 choose the ambience list", "list 4 into the cell 0x57e0f8"),
        ("0x44f06a", 0x44F070, "0x44efd4 choose the ambience list", "list 3 into the cell 0x57e0f8"),
        ("0x44f07b", 0x44F081, "0x44efd4 choose the ambience list", "list 2 into the cell 0x57e0f8"),
        ("0x44f087", 0x44F08D, "0x44efd4 choose the ambience list", "list 1 into the cell 0x57e0f8"),
    ],
    "clips": [
        ("0x42aa04", 0x42AA06, "0x42a970 pick a clip", "returns the entry 0x4a7724 + 8 x clip (clip from the speaker's range, random unless a variant is given)"),
        ("0x42aa5f", 0x42AA63, "0x42aa11 least-played diplomacy clip", "play count w[+0] of each clip of the range"),
        ("0x42aa6b", 0x42AA6F, "0x42aa11 least-played diplomacy clip", "the lowest count so far"),
        ("0x42aa8f", 0x42AA93, "0x42aa11 least-played diplomacy clip", "from a random clip of the range onward, wrapping, the first whose count is the lowest"),
        ("0x42ab53", 0x42AB56, "0x42aaa3 idle clip", "file name d[+2] of a random clip of the speaker's idle range (Oolan: 1 in 10 a LOOP clip unless 0x499c20)"),
        ("0x42ad9d", 0x42ADA1, "0x42ad8b show a diplomacy clip", "play count w[+0] + 1"),
        ("0x42adbd", 0x42ADC0, "0x42ad8b show a diplomacy clip", "file name d[+2]"),
        ("0x42adc7", 0x42ADCB, "0x42ad8b show a diplomacy clip", "transcript string number w[+6]"),
        ("0x42b65e", 0x42B662, "0x42b5d8 Show Video dialog", "transcript string w[+6] of every clip 0-1463 for the list (0: 'Video #%d')"),
        ("0x42b71f", 0x42B723, "0x42b5d8 Show Video dialog", "transcript of the chosen clip"),
        ("0x42b73c", 0x42B73F, "0x42b5d8 Show Video dialog", "file name of the chosen clip, played by 0x454402"),
        ("0x43b6cc", 0x43B6CE, "0x43b4d7 help display", "entry of the help entry's own clip (+6), played by 0x454851 as Oolan"),
        ("0x44d31f", 0x44D321, "0x44d2cf Oolan's Advice (tutorial)", "entry of the record's clip w[0x499c42 + 10 r], played by 0x454851 as Oolan"),
        ("0x44d42a", 0x44D42C, "0x44d2cf Oolan's Advice (tutorial)", "the same clip again (Repeat)"),
    ],
    "clip_ranges": [
        ("0x42a984", 0x42A987, "0x42a970 pick a clip", "speaker 7: first clip d[0x478dfc + 8s]"),
        ("0x42a98b", 0x42A98E, "0x42a970 pick a clip", "speaker 7: last clip d[0x478e00 + 8s]"),
        ("0x42a999", 0x42A99C, "0x42a970 pick a clip", "speaker 8: first clip d[0x478e5c + 8s]"),
        ("0x42a9a0", 0x42A9A3, "0x42a970 pick a clip", "speaker 8: last clip d[0x478e60 + 8s]"),
        ("0x42a9b0", 0x42A9B3, "0x42a970 pick a clip", "race speaker r: first clip d[0x47853c + 56s + 8r]"),
        ("0x42a9c1", 0x42A9C4, "0x42a970 pick a clip", "race speaker r: last clip d[0x478540 + 56s + 8r]"),
        ("0x42aa31", 0x42AA34, "0x42aa11 least-played diplomacy clip", "first clip of situation s for the sender's race"),
        ("0x42aa42", 0x42AA45, "0x42aa11 least-played diplomacy clip", "last clip"),
        ("0x42aace", 0x42AAD1, "0x42aaa3 idle clip", "speaker -1: first idle clip of the local player's race"),
        ("0x42aae7", 0x42AAEA, "0x42aaa3 idle clip", "speaker -1: last idle clip"),
        ("0x42aaf0", 0x42AAF2, "0x42aaa3 idle clip", "speaker 7: first Skirineen idle clip"),
        ("0x42aaf6", 0x42AAF8, "0x42aaa3 idle clip", "speaker 7: last"),
        ("0x42ab19", 0x42AB1B, "0x42aaa3 idle clip", "speaker 8: first Oolan idle clip"),
        ("0x42ab1f", 0x42AB21, "0x42aaa3 idle clip", "speaker 8: last"),
        ("0x42ab27", 0x42AB29, "0x42aaa3 idle clip", "speaker 8, 1 in 10: first LOOP clip (Oolan situation 1)"),
        ("0x42ab2d", 0x42AB2F, "0x42aaa3 idle clip", "last LOOP clip"),
        ("0x42ab35", 0x42AB38, "0x42aaa3 idle clip", "race speaker r: first idle clip"),
        ("0x42ab3c", 0x42AB3F, "0x42aaa3 idle clip", "race speaker r: last idle clip"),
        ("0x42ab89", 0x42AB8C, "0x42ab60 head clip (no caller)", "speaker -1: first clip of situation 1 for the local race"),
        ("0x42ab92", 0x42AB93, "0x42ab60 head clip (no caller)", "speaker 7: Skirineen situation 1"),
        ("0x42ab99", 0x42AB9A, "0x42ab60 head clip (no caller)", "speaker 8: Oolan situation 4"),
        ("0x42aba0", 0x42ABA3, "0x42ab60 head clip (no caller)", "race speaker r: situation 1"),
        ("0x42abd4", 0x42ABD7, "0x42abab tail clip (no caller)", "speaker -1: first clip of situation 2 for the local race"),
        ("0x42abdd", 0x42ABDE, "0x42abab tail clip (no caller)", "speaker 7: Skirineen situation 2"),
        ("0x42abe4", 0x42ABE5, "0x42abab tail clip (no caller)", "speaker 8: Oolan situation 5"),
        ("0x42abeb", 0x42ABEE, "0x42abab tail clip (no caller)", "race speaker r: situation 2"),
    ],
    "race_movies": [
        ("0x45b99b", 0x45B99E, "0x45b95f Select Your Race: show the chosen race",
         "movie d[0x4af1b4 + 4 x race] (race 0x4af1b0) into control 17 by 0x4540fe, not in the tutorial (0x499c20); else the still 0x4546ad"),
    ],
    "race_movies_2": [
        ("0x45c793", 0x45C796, "0x45c6c7 Select Your Landing Site: next player to pick",
         "movie d[0x4af2b0 + 4 x race of the picking player 0x57f5e4] as a pop-up by 0x454013 (called from 0x45c91e and 0x45c7b5)"),
    ],
    "cd_check": [
        ("0x42fcc9", 0x42FCCC, "0x42fc40 CD check (timer, once)", "name d[0x47933c + 8i], i = random number mod 13, after the CD path"),
        ("0x42fcf8", 0x42FCFB, "0x42fc40 CD check (timer, once)", "size d[0x479340 + 8i], compared with the file size FindFirstFileA gives"),
    ],
}

# Instruction bytes that hold the variant rule of 0x44e95a (checked before they are used).
VARIANT_BYTES = [
    (0x44E9B4, "8bc683e818740a48743183e80674", "switch on the sound number: 24 (0x18), 25, 31 (25 + 6)"),
    (0x44E9C5, "e8cc1cffffb964000000", "sound 24: random number, divisor 100"),
    (0x44E9D7, "c745fc09000000", "sound 24, remainder not 0: 9 variants"),
    (0x44E9E0, "8b3d4c034a00c745fc03000000", "sound 24, remainder 0: the name of entry 51, 3 variants"),
    (0x44E9EF, "c745fc0d000000", "sound 25: 13 variants"),
    (0x44E9F8, "c745fc07000000", "sound 31: 7 variants"),
    (0x44EA19, "6a61", "the letter looked for: 'a' (0x45f574, the first 'a' of the name)"),
    (0x44EA2C, "e8651cffff33d2f775fc80c261", "the letter becomes 'a' + random number mod the variant count"),
]

# The ambience list choice of 0x44efd4, checked by its bytes.
AMB_CHOICE_BYTES = [
    (0x44EFE4, "33c08bc8c1e10503cf81c140010000", "36 squares of 32 bytes from territory +0x140"),
    (0x44EFF3, "8b511485d2742a46", "a square with a building (+0x14) counts"),
    (0x44EFFB, "0fbe4a0583f902", "building kind b[+5] 2"),
    (0x44F004, "0fbe4a0583f903", "3"),
    (0x44F00D, "0fbe4a0583f904", "4"),
    (0x44F016, "66837a140075", "and w[+0x14] == 0 (finished)"),
    (0x44F025, "83f8247cbc", "36 squares"),
    (0x44F04E, "83fe087c12", "8 or more buildings"),
    (0x44F065, "83fe057c0c", "5 or more"),
    (0x44F076, "83fe037c0c", "3 or more"),
]

# Data-section sound cells: (address, size, name, meaning). Every relocated holder of an address in
# 0x4a00a0-0x4a027f or 0x4a04a8-0x4a04bf must fall in one of them.
CELLS = [
    (0x4A00A0, 64, "channel_records", "8 records of 8 bytes, one per channel: +0 state (0 free, 1 loaded by 0x44e95a at 0x44eaab, 2 started by 0x44ec58 at 0x44ed8f after AIL_start_sample), +4 the sound number (0x44eab6); 0x44e885 picks a channel by them"),
    (0x4A00E0, 256, "name_buffer", "file name used by 0x44e95a for a negative sound number (copied at 0x44ea59); no instruction writes it"),
    (0x4A01E0, 128, "ail_functions", "32 pointers to WAIL32.DLL functions, filled by the loader 0x44e1db (31 of them, 0x4a01e0-0x4a0258); until then each points to a stub that returns 0 (0x44e130, 0x44e133, 0x44e13c, 0x44e145, 0x44e14e)"),
    (0x4A0260, 32, "sound_file_images", "8 loaded sound file images, one per channel: read by FILE_read in 0x44e95a (0x44ea85), given to AIL_set_sample_file in 0x44ec58 (0x44ed14), freed by MEM_free_lock (0x44e994); the sample handles are at 0x57e0d0"),
    (0x4A04A8, 4, "voice_chat", "1 when Mpsound.dll started (0x44e5c4, set 0 at 0x44e589): the voice poll 0x44e60c runs"),
    (0x4A04AC, 4, "scroll_lock", "voice recorder state of 0x44e60c: 2 while Scroll Lock is down"),
    (0x4A04B0, 4, "music_file", "handle of the open music file, -1 when none (0x44ef0a, 0x44eee3)"),
    (0x4A04B4, 4, "music_mode", "0 stopped, 1 title, 2 race, 3 combat (0x44f579, 0x44f52c, 0x44f557, 0x44f592)"),
    (0x4A04B8, 4, "paused", "1 while any pause reason is set (0x44f44a / 0x44f4b7)"),
    (0x4A04BC, 4, "pause_reasons", "bits: 1 video playing, 2 window inactive, 4 voice chat"),
]
CELL_SPANS = [(0x4A00A0, 0x4A0280), (0x4A04A8, 0x4A04C0)]


# ---------------------------------------------------------------- step 2: sound rules and calls
# Routines read by hand (sessions 40 and 101), each checked by a SHA-256 of its bytes up to the next
# push ebp; mov ebp,esp: (end, hash, what it does).
SOUND_ROUTINES = {
    0x44E1DB: (0x44E5D3, "83d34f0c348d0bf1", "load WAIL32.DLL (31 GetProcAddress calls), open the digital driver (driver_open), allocate the music buffers (0x44e157), start Mpsound.dll voice chat"),
    0x44E885: (0x44E95A, "6a975982c094e4e2", "pick an effect channel (channel_choice)"),
    0x44E95A: (0x44EACB, "5115af4ead581985", "load a sound into a channel (file name, random variant)"),
    0x44EACB: (0x44EB29, "3033865b120be7e4", "load a sound without playing it; called only by 0x44ee6f"),
    0x44EB29: (0x44EC58, "77f71414396a6368", "open the digital driver with (rate, bits, channels, show box) and allocate up to 8 sample channels"),
    0x44EC58: (0x44EDA3, "5d36050b94fe3f42", "play sound n (n, volume %, pitch %, pan, force): player"),
    0x44EDA3: (0x44EDBA, "93def794b1792dc4", "play n centred at volume 100 and pitch 100"),
    0x44EDBA: (0x44EDE2, "b29d0cc1085d8cdb", "play n with pan p, volume 100, random pitch"),
    0x44EDE2: (0x44EE0B, "76d0fc65d3349828", "play n with pan p and volume v, random pitch (ambience)"),
    0x44EE0B: (0x44EE3E, "47e41ccb5dfb4ec9", "play n looping (loop count 99) with pan p and pitch q, volume 100; returns the channel"),
    0x44EE3E: (0x44EE58, "3236a388c67d3dee", "set the pan of a channel"),
    0x44EE58: (0x44EE6F, "de4e7d6c26a8da25", "end the sample of a channel"),
    0x44EE6F: (0x44EEE3, "200213e4c944a732", "load and play up to four sounds centred; called by nothing"),
    0x44EEE3: (0x44EF0A, "7d7b3ee4de1a099b", "close the music file"),
    0x44EF0A: (0x44EFD4, "878443bd5c44ffd3", "start music track t (music_tracks)"),
    0x44EFD4: (0x44F098, "d03c97f8994c461b", "choose the ambience list"),
    0x44F098: (0x44F3C6, "3eb0d1b805c3a45c", "run the three ambience slots (ambience_slots)"),
    0x44F3C6: (0x44F431, "c6e2064ff5fbab58", "stop the ambience slots"),
    0x44F431: (0x44F44A, "feef5ad658bdc6f8", "start the ambience: stop, choose the list, run"),
    0x44F44A: (0x44F4B7, "49085dce8aa9dd26", "pause for a reason bit"),
    0x44F4B7: (0x44F52C, "1a0ee4f9fe504529", "resume for a reason bit"),
    0x44F52C: (0x44F557, "386e71db7e3402fe", "music mode 2 (race) unless already 2"),
    0x44F557: (0x44F592, "c0009f967e1d04ce", "music mode 3 (combat); its block from 0x44f579 is mode 1 (title)"),
    0x44F592: (0x44F5A3, "b1c34213f91979ba", "music mode 0 (stopped)"),
    0x44F5A3: (0x44F6C5, "8d2af53afe141c9d", "music tick: pick and start the next track (music_tracks)"),
    0x44F6C5: (0x44F70C, "f775a62dfbc1a168", "stop sound n on every channel that holds it"),
    0x44E6E2: (0x44E7FA, "78ecaf560f1cefdf", "feed the music stream"),
    0x44E7FA: (0x44E885, "7ea8769407ee0394", "sound poll: video pause, voice chat, music tick, stream feed"),
    0x440878: (0x4408E1, "132721f66ee18077", "find a file: as named, else on the CD"),
    0x452074: (0x45208E, "df15c05ed5bc8dbc", "pan of a battle-screen x: (x - d[0x477edc]) x 128 / d[0x477ee4]"),
    0x45232F: (0x45254C, "b59cb2ef052c1375", "unit fires: sound type - 1"),
    0x45254C: (0x4525DF, "e02f03e5dda26b53", "explosion effect (group 134 + kind) with sound 31"),
    0x4525DF: (0x452709, "2846d3c7c7df2998", "hit effect with its sound"),
    0x452709: (0x452778, "85906398aba14859", "Mind Blast cast: sound 32"),
    0x452778: (0x4527E7, "d01856d91cbf6a70", "Mind Control cast: sound 33"),
    0x452815: (0x45287B, "93fbfae58ee74a07", "battle cries"),
    0x45287B: (0x452995, "00c4d2922ee32513", "Juggernaut engine loop"),
    0x452995: (0x4529E9, "71628bf072a844b1", "stop a Juggernaut's loop"),
    0x4529E9: (0x452A38, "34fe7f8a56edd959", "stop both Juggernaut loops"),
    0x452A38: (0x452AB9, "575356ca6750ff7a", "Juggernaut hits its building: sound 49"),
    0x452AB9: (0x452B50, "af35e1621a52fc52", "shot hits a building: sound 29 or 30"),
    0x452B50: (0x452D33, "d71b86fbbac9a11a", "unit destroyed: explosion and death sound by class"),
}

# Every call of a routine that starts or stops a sound: call -> (routine, sound, bytes before the
# call that hold the sound argument, pan, when). The script stops on a call not listed.
SOUND_CALLS = {
    0x44EDA3: {0x421DA2: ("0x421ac3 animation interpreter, opcode 11", 18, "6a12", "centred", "settlement view: a Laser, Energy or Anti Matter Defense test-fires (script 0x4adeca)"),
               0x44EEB3: ("0x44ee6f (called by nothing)", "argument 1", "53", "centred", "never"),
               0x44EEBE: ("0x44ee6f (called by nothing)", "argument 2", "56", "centred", "never"),
               0x44EEC9: ("0x44ee6f (called by nothing)", "argument 3", "57", "centred", "never"),
               0x44EED7: ("0x44ee6f (called by nothing)", "argument 4", "ff7514", "centred", "never")},
    0x44EDBA: {0x452366: ("0x45232f unit fires", "unit type - 1 (0-23)", "4850", "the unit's x (0x452074)", "a unit fires"),
               0x4525D1: ("0x45254c explosion", 31, "6a1f", "the new effect sprite's +0xe word, 0 then (0x4525c4; spec .123968)", "an explosion (spec .125263)"),
               0x4526F3: ("0x4525df hit", "24, 26, 27, 34 or 35 (hit_choice)", "53", "the source's x", "a shot hits"),
               0x4526FD: ("0x4525df hit", "24, 26, 27, 34 or 35 (hit_choice)", "53", "centred (0x40)", "a shot hits, no source"),
               0x452730: ("0x452709 Mind Blast", 32, "6a20", "the caster's x", "Cyth Mind Blast cast"),
               0x45279F: ("0x452778 Mind Control", 33, "6a21", "the caster's x", "Re'Lu Mind Control cast"),
               0x45286A: ("0x452815 battle cries", "36 + cry (battle_cries)", "8d472450", "centred (0x40)", "battle start, once per Berserk unit"),
               0x452AA1: ("0x452a38 Juggernaut hit", 49, "6a31", "the Juggernaut's x", "a Juggernaut hits its building"),
               0x452B31: ("0x452ab9 building hit", 29, "6a1d", "the new effect sprite's +0xe word, 0 then (spec .123968)", "a shot from infantry or Command Corps hits a building"),
               0x452B45: ("0x452ab9 building hit", 30, "6a1e", "the new effect sprite's +0xe word, 0 then (spec .123968)", "any other shot hits a building"),
               0x452C6D: ("0x452b50 unit destroyed", "by class (death_sounds)", "ff75fc", "the unit's x", "a unit is destroyed")},
    0x44EDE2: {0x44F326: ("0x44f098 ambience slots", "the list entry drawn", "57", "left, centre or right at random", "settlement view ambience")},
    0x44EE0B: {0x452943: ("0x45287b Juggernaut loop", "46 + random number below 3", "83c22e52", "the Juggernaut's x", "a Juggernaut heads for a building it is not next to")},
    0x44F6C5: {0x421DA9: ("0x421ac3 animation interpreter, opcode 11", 53, "6a35", None, "the test-fire stops birds_1"),
               0x421DB0: ("0x421ac3 animation interpreter, opcode 11", 54, "6a36", None, "the test-fire stops birds_2")},
}
WRAPPER_NAMES = {0x44EDA3: "play_centred", 0x44EDBA: "play_battle", 0x44EDE2: "play_ambience", 0x44EE0B: "play_loop", 0x44F6C5: "stop_sound"}
PLAY_CALLERS = {0x44EC58: [0x44EDB1, 0x44EDD9, 0x44EE02, 0x44EE1C]}     # the player is called only by the four wrappers


def imm(exe, a, prefix, size=4, signed=False):
    """The immediate of the instruction at a, after its checked opcode bytes."""
    p = bytes.fromhex(prefix)
    got = exe.read(a, len(p))
    if got != p:
        raise SystemExit("instruction at %s: bytes %s, expected %s" % (h(a), got.hex(), prefix))
    raw = exe.read(a + len(p), size)
    return int.from_bytes(raw, "little", signed=signed)


def check_sound_routines(exe):
    import hashlib
    for a, (end, want, _) in SOUND_ROUTINES.items():
        got = hashlib.sha256(exe.read(a, end - a)).hexdigest()[:16]
        if got != want:
            raise SystemExit("routine %s: hash %s, expected %s" % (h(a), got, want))


def sound_calls(exe):
    from computer_players import calls_of
    out = []
    for t, calls in SOUND_CALLS.items():
        found = set(calls_of(exe, t))
        if found != set(calls):
            raise SystemExit("calls of %s: %s, listed %s" % (h(t), sorted(map(h, found)), sorted(map(h, calls))))
        for c, (rt, sound, before, pan, when) in sorted(calls.items()):
            b = bytes.fromhex(before)
            if exe.read(c - len(b), len(b)) != b:
                raise SystemExit("call %s: bytes before it %s, expected %s" % (h(c), exe.read(c - len(b), len(b)).hex(), before))
            out.append([h(c), rt, WRAPPER_NAMES[t], sound, pan, when])
    for t, calls in PLAY_CALLERS.items():
        if sorted(calls_of(exe, t)) != calls:
            raise SystemExit("calls of the player %s" % h(t))
    return out


def sound_rules(exe):
    pitch_lo = imm(exe, 0x44EDD0, "83c2", 1)
    pitch_n = imm(exe, 0x44EDC7, "b9")
    if (imm(exe, 0x44EDF8, "83c2", 1), imm(exe, 0x44EDEF, "b9"), imm(exe, 0x45291F, "83c6", 1), imm(exe, 0x452914, "b9")) != (pitch_lo, pitch_n) * 2:
        raise SystemExit("the random pitch differs between its three sites")
    need_bytes(exe, 0x44EDA6, "6a006a406a646a64", "play_centred pushes: force 0, pan 0x40, pitch 100, volume 100")
    for at in (0x44EDBD, 0x44EDE5, 0x44EE0F):
        need_bytes(exe, at, "6a00", "the other wrappers push force 0 first")
    need_bytes(exe, 0x44EC6D, "f705b8044a00feffffff750ff605b8044a0001740e837d18007508",
               "player: paused & ~1 -> refused; paused and force 0 -> refused")
    need_bytes(exe, 0x44F4A8, "c705b8044a0001000000", "pause sets the paused cell to 1")
    need_bytes(exe, 0x44F520, "33c0a3b8044a00", "resume sets the paused cell to 0")
    rate = imm(exe, 0x44ED55, "694510")
    channels = imm(exe, 0x44EC41, "83fb", 1)
    need_bytes(exe, 0x44E8B8, "bb01000000", "channel search starts at 1")
    need_bytes(exe, 0x44E8B1, "8b07483bd87ce7", "channel search stops before count - 1")
    amb = {
        "slots": imm(exe, 0x44F02A, "c705f4e05700"),
        "draw": "random number & %d (0x44f2a4)" % imm(exe, 0x44F2A4, "83e0", 1),
        "pans": [imm(exe, a, "c745f8") for a in (0x44F2EF, 0x44F2F8, 0x44F301)],
        "pan_choice": "random number mod %d: 0, 1, 2 (0x44f2da)" % imm(exe, 0x44F2DA, "b9"),
        "start_volume": {"loop flag 1": 0, "loop flag 0": imm(exe, 0x44F318, "c745f4")},
        "loop_count": imm(exe, 0x44F349, "6a", 1),
        "fade_in_step": imm(exe, 0x44F167, "83c0", 1),
        "fade_out_step": imm(exe, 0x44F22B, "83c0", 1, signed=True),
        "full_volume": imm(exe, 0x44F1B9, "837df4", 1),
        "hold_ms": [imm(exe, 0x44F1DA, "81c7"), imm(exe, 0x44F1DA, "81c7") + imm(exe, 0x44F1C8, "b9") - 1],
        "wait_after_end_ms": [imm(exe, 0x44F10F, "81c2"), imm(exe, 0x44F10F, "81c2") + imm(exe, 0x44F0FD, "b9") - 1],
        "silence_ms": -SILENCE,
        "states": "slot record 16 bytes at 0x57e104 (+0 state, +4 channel, +8 volume, +0xc time): 0 draw, 1 wait until the time, 2 fade in, 3 hold, 4 fade out, 5 playing; a channel whose sample has ended (AIL status 2) in state 2-5 goes to 1 with the wait after end; a silence entry goes to 1 with the time now + 6000",
        "volume": "the slot's volume v (0-100) is set as min(v x sound volume 0x47fb40 / 100, sound volume) on every step",
    }
    music = {
        "title": {"rate": imm(exe, 0x44EF40, "68"), "format": 2, "tracks": "21 + (random number & %d)" % imm(exe, 0x44F667, "83e0", 1),
                  "first": imm(exe, 0x44F66A, "8d70", 1)},
        "race": {"choice": "random number mod %d: %d or more track 3, %d or more track 2, else track 1" % (
                     imm(exe, 0x44F674, "b9"), imm(exe, 0x44F68C, "83f8", 1), imm(exe, 0x44F696, "83f8", 1)),
                 "index": "race b[d[0x47fa78] + 2] x 3 + (track - 1)",
                 "wait_ms": "after a race track ends: (random number mod %d) x %d before the next" % (imm(exe, 0x44F634, "b9"), imm(exe, 0x44F63D, "69c2"))},
        "combat": {"tracks": "%d + random number mod %d" % (imm(exe, 0x44F6B8, "8d70", 1), imm(exe, 0x44F6AD, "b9"))},
        "rate_other": imm(exe, 0x44EF63, "68"),
        "format_other": 0,
        "format_note": "the format argument of AIL_set_sample_type(channel 0, format, flags) at 0x44ef5b (title) and 0x44ef7e (other music); the flags argument is 0 in both; Miles format codes: 0 mono 8-bit, 2 stereo 8-bit",
        "open_fails": "Background Music On (0x47fad0) is set to 0 (0x44efb8)",
    }
    need_bytes(exe, 0x44EF51, "6a006a02", "title flags 0, format 2")
    need_bytes(exe, 0x44EF74, "6a006a00", "other flags 0, format 0")
    cries = {"cry": "random number mod %d, plus %d when a second random number mod %d is 0" % (
                 imm(exe, 0x45283E, "b9"), imm(exe, 0x45285B, "83c7", 1), imm(exe, 0x45284E, "b9")),
             "sound": "%d + cry" % imm(exe, 0x452866, "8d47", 1),
             "count": "one play per unit of the battle for which 0x4240f3 (Berserk applies) is true"}
    need_bytes(exe, 0x452864, "6a40", "cries centred")
    hit = {"rule": "effect group 0x%x: %d; group 0x%x: %d; else target class 1 or 6 (infantry, Command Corps): %d; "
                   "else shooter class 1 or 6: %d, otherwise %d" % (
                imm(exe, 0x452675, "81ff"), imm(exe, 0x45267D, "bb"), imm(exe, 0x452684, "81ff"), imm(exe, 0x45268C, "bb"),
                imm(exe, 0x4526BC, "bb"), imm(exe, 0x4526C3, "bb"), imm(exe, 0x4526C3, "bb") + 1)}
    index = list(exe.read(0x452B8D, 11))
    targets = struct.unpack("<5I", exe.read(0x452B98, 20))
    sound_at = {0x452BAC: imm(exe, 0x452BAC, "c745fc"), 0x452BBF: imm(exe, 0x452BBF, "c745fc"), 0x452BD0: imm(exe, 0x452BD0, "c745fc"),
                0x452BE1: imm(exe, 0x452BE1, "c745fc"), 0x452BF2: imm(exe, 0x452BF2, "c745fc")}
    death = [[c, sound_at[targets[k]]] for c, k in enumerate(index)]
    return {
        "player": {"routine": "0x44ec58", "arguments": "sound n, volume % v, pitch % q, pan p (0 left - 127 right), force f",
                   "refused": "when Sound Effects On 0x47fad4 is 0, when the sound is paused (0x4a04b8, any reason) and f is 0, when WAIL32.DLL or the driver is missing, when no channel is free, or when the sound's file cannot be loaded, which also sets Sound Effects On to 0 (0x44ea92-0x44eaa2); all four wrappers pass f = 0, so no effect starts while paused (the test 0x4a04b8 & ~1 at 0x44ec6d never fires: pause 0x44f44a writes 1 and resume 0x44f4b7 writes 0, the reason bits are in 0x4a04bc)",
                   "volume": "min(v x sound volume 0x47fb40 / 100, sound volume)",
                   "rate_hz": "q x %d / 100" % rate,
                   "reload": "the file is loaded again (0x44e95a) unless the channel's record says it holds sound n already"},
        "channels": {"opened": "up to %d (0x44eb29), count in 0x57e0f0" % channels,
                     "music": 0, "effects": "1 to count - 2 (0x44e885)",
                     "choice": "among channels whose sample has ended (AIL status 2): first one whose record holds sound n in state 1 or 2, then one in state 0, then state 2, then state 1; none: -1, the sound is not played"},
        "pitch": {"random": "%d + random number mod %d (0x44edba, 0x44ede2, 0x45290f)" % (pitch_lo, pitch_n),
                  "range_percent": [pitch_lo, pitch_lo + pitch_n - 1], "centred_calls": 100},
        "pan": {"battle": "0x452074(x): (x - d[0x477edc]) x 128 / d[0x477ee4]", "centred": 0x40},
        "ambience": amb, "music": music, "battle_cries": cries, "hit_choice": hit,
        "death_sounds": {"by_class": death, "index_table": "0x452b8d (classes 0-10) -> case table 0x452b98",
                         "classes": "0 none, 1 infantry, 2 artillery, 3 aircraft, 4 Sea Transport, 5 warship, 6 Command Corps, 7 Scout, 8 Colonizer, 9 warhead, 10 fortification"},
        "juggernaut": {"sound": "46 + random number mod %d" % imm(exe, 0x452936, "b9"), "loops": "at most two (slots 0x4a7510, 0x4a7514; channels 0x4a7518, 0x4a751c)"},
        "variant_routine": "0x44e95a (sound_files.variant_rule)",
        "routines": [[h(a), h(e), hs, what] for a, (e, hs, what) in SOUND_ROUTINES.items()],
    }


def routine(exe, a):
    try:
        return h(routine_of(exe, a))
    except ValueError:
        return None


def holders_in(exe, lo, hi):
    fx = fixups(exe)
    return sorted(x for x in dword_hits(exe, lo, hi) if x in fx)


def check_readers(exe, key, lo, hi):
    listed = {r[1] for r in READERS[key]}
    found = set(holders_in(exe, lo, hi))
    if found != listed:
        raise SystemExit("%s: relocated holders %s, listed %s" % (
            key, sorted(map(h, found - listed)), sorted(map(h, listed - found))))
    return [[r[0], r[2], r[3]] for r in READERS[key]]


def load_wail_names(data_dir):
    s = json.load(open(os.path.join(data_dir, "strings.json"), encoding="utf-8"))
    w = s["tables"]["dll_function_names"]["loaders"]["wail32"]
    return {int(f[3], 16): (f[2], f[1], f[0]) for f in w["functions"]}


def name_table(exe, base, n):
    fx = fixups(exe)
    out = []
    for i in range(n):
        a = base + 4 * i
        if a not in fx:
            raise SystemExit("%s entry %d is not in the relocation table" % (h(base), i))
        p = u32(exe, a)
        if not base + 4 * n <= p < NAMES_END and not 0x4A06C0 <= p < NAMES_END:
            raise SystemExit("%s entry %d points outside the names (%s)" % (h(base), i, h(p)))
        out.append((p, exe.cstr(p)))
    return out


def base_name(path):
    return path.replace("\\", "/").split("/")[-1].rsplit(".", 1)[0].lower()


def build(exe, data_dir):
    check_sound_routines(exe)
    for a, hx, what in VARIANT_BYTES + AMB_CHOICE_BYTES:
        need_bytes(exe, a, hx, what)
    files = name_table(exe, SOUND_FILES, N_SOUNDS)
    flags = list(exe.read(LOOP_FLAGS, N_SOUNDS))
    if any(f not in (0, 1) for f in flags):
        raise SystemExit("loop flag other than 0 or 1")
    variants = {24: (9, "hit"), 25: (13, "die"), 31: (7, "bldg")}
    first_at = {}
    rows = []
    for n, (p, name) in enumerate(files):
        row = [n, name, h(p), flags[n]]
        if p in first_at:
            row.append("same name as sound %d" % first_at[p])
        else:
            first_at[p] = n
        rows.append(row)

    def variant_names(name, count):
        i = name.index("a")
        return [name[:i] + chr(0x61 + k) + name[i + 1:] for k in range(count)]

    var = []
    for n, (count, _) in sorted(variants.items()):
        var.append({"sound": n, "file": files[n][1], "variants": count, "names": variant_names(files[n][1], count)})
    var[0]["rare"] = {"one_in": 100, "sound_file_entry": 51, "file": files[51][1], "variants": 3,
                      "names": variant_names(files[51][1], 3)}
    music = name_table(exe, MUSIC_FILES, N_TRACKS)
    tracks = []
    for t, (p, name) in enumerate(music):
        use = ("race %d %s, track %d" % (t // 3, RACES[t // 3], t % 3 + 1) if t < 21 else
               "title %d" % (t - 20) if t < 25 else "combat %d" % (t - 24))
        tracks.append([t, name, h(p), use])
    lists = []
    for k, a in enumerate(AMBIENCE):
        vals = list(struct.unpack("<32i", exe.read(a, 4 * N_AMB)))
        for v in vals:
            if v != SILENCE and not 0 <= v < N_SOUNDS:
                raise SystemExit("ambience list %d: entry %d" % (k + 1, v))
        lists.append({"list": k + 1, "address": h(a),
                      "entries": [v if v == SILENCE else [v, base_name(files[v][1])] for v in vals]})
    amb_holders = holders_in(exe, AMBIENCE[0], AMBIENCE[-1] + 4 * N_AMB)
    # cells
    wail = load_wail_names(data_dir)
    fx = fixups(exe)
    hold = []
    for lo, hi in CELL_SPANS:
        hold += holders_in(exe, lo, hi)
    cells = []
    covered = set()
    for a, size, name, meaning in CELLS:
        hs = [x for x in hold if a <= u32(exe, x) < a + size]
        covered |= set(hs)
        c = {"address": h(a), "size": size, "name": name, "meaning": meaning,
             "initial": exe.read(a, size).hex() if size <= 8 else None,
             "holders": [[h(x), h(u32(exe, x)), routine(exe, x)] for x in hs]}
        if name == "ail_functions":
            ptrs = []
            for i in range(32):
                ca = a + 4 * i
                nm = wail.get(ca)
                ptrs.append([h(ca), h(u32(exe, ca)), nm[0] if nm else None, nm[2] if nm else None])
            c["pointers"] = ptrs
            c["pointers_note"] = "[cell, stub it holds in the exe, function the loader 0x44e1db puts there, the GetProcAddress call]; the last cell 0x4a025c is filled by nothing: its only call (0x44e789 in the music feed 0x44e6e2) is reached only when 0x57e100 is not 0, and the one instruction that writes 0x57e100 (0x44e48c) writes 0"
            c["initial"] = None
        elif size > 8:
            c["initial"] = "all 0" if not any(exe.read(a, size)) else exe.read(a, size).hex()
        cells.append(c)
    # 'filled by nothing' / 'no instruction writes it': every holder of the cell, by its bytes
    for cell, want in ((0x57E100, [(0x44E48A, "33c0a300e15700"), (0x44E753, "833d00e1570000")]),
                       (0x4A00E0, [(0x44EA59, "bfe0004a00")]), (0x4A025C, [(0x44E789, "ff155c024a00")])):
        hs = holders_in(exe, cell, cell + 4)
        if len(hs) != len(want):
            raise SystemExit("holders of %s: %s" % (h(cell), list(map(h, hs))))
        for a, hx in want:
            need_bytes(exe, a, hx, "holder of %s" % h(cell))
    left = set(hold) - covered
    if left:
        raise SystemExit("sound cell holders outside the listed cells: %s" % sorted(map(h, left)))
    data = {
        "file": "audio_video.json",
        "source": "DEADLOCK.exe v1.31 (GOG), SHA-256 c60867df...",
        "made_by": "rewrite/tools/audio_video.py",
        "notes": [
            "Addresses are virtual addresses (image base 0x400000); names are Windows-1252 text at the address given.",
            "readers: [instruction, routine, what it does]. The readers of each table are all the instructions that the exe's base relocation table marks as holding an address inside it.",
            "File names are relative to the game folder; a name that does not open there is tried again with the CD path 0x4dd938 in front when a CD was found (0x440878).",
        ],
        "tables": {
            "sound_files": {
                "address": h(SOUND_FILES), "element": "pointer to text", "shape": [N_SOUNDS],
                "title": "Sound file table: sound number -> WAV file",
                "columns": ["sound", "file", "name address", "loop flag (loop_flags)", "note"],
                "readers": check_readers(exe, "sound_files", SOUND_FILES, LOOP_FLAGS),
                "spec": "Assets: audio .123644, code map .127809", "ui": "U11.3",
                "values": rows,
                "variants": var,
                "variant_rule": "0x44e95a: for sounds 24, 25 and 31 the name is copied, its first 'a' (0x45f574) is found and replaced by 'a' + (random number mod the variant count) (0x440696, the first generator); for sound 24 a random number mod 100 is drawn first and when it is 0 the name of entry 51 (eye_a) is used with 3 variants.",
            },
            "loop_flags": {
                "address": h(LOOP_FLAGS), "element": "uint8", "shape": [N_SOUNDS],
                "title": "Per-sound flag: 1 = loop with fade (ambience)",
                "readers": check_readers(exe, "loop_flags", LOOP_FLAGS, MUSIC_FILES),
                "spec": "Assets: audio .125716, .127872",
                "values": flags,
            },
            "music_files": {
                "address": h(MUSIC_FILES), "element": "pointer to text", "shape": [N_TRACKS],
                "title": "Music file table: track -> RAW file",
                "index": "race x 3 + track (0-20, races in race order), 21-24 titles, 25-27 combat",
                "columns": ["track", "file", "name address", "use"],
                "readers": check_readers(exe, "music_files", MUSIC_FILES, MUSIC_FILES + 4 * N_TRACKS),
                "spec": "Assets: audio, Music .126827, .127218, code map .128021", "ui": "U11.2",
                "values": tracks,
            },
            "ambience_lists": {
                "address": h(AMBIENCE[0]), "element": "int32", "shape": [4, N_AMB],
                "title": "Settlement ambience lists 1-4: sound number, or -6000 for 6 seconds of silence",
                "readers": check_readers(exe, "ambience_lists", AMBIENCE[0], AMBIENCE[-1] + 4 * N_AMB),
                "choice": "0x44efd4(territory): counts the 36 squares (territory +0x140, 32 bytes each) that hold a building (+0x14) and notes whether one of them is finished (w[+0x14] == 0) with kind b[+5] 2, 3 or 4; list 4 when 8 or more buildings and such a one, else list 3 from 5, list 2 from 3, else list 1; the list address goes into 0x57e0f8, which 0x44f098 reads as d[0x57e0f8 + 4 x (random number & 31)] (0x44f2ad)",
                "spec": "Assets: audio, Settlement ambience .125716, .126162", "ui": "U11.3",
                "lists": lists,
            },
            "sound_rules": dict(title="How sounds and music are played (read from the code)",
                                spec="Assets: audio .123776-.124164, .125716, Music .126827", ui="U11.1-U11.3",
                                **sound_rules(exe)),
            "sound_calls": {
                "title": "Every call that starts or stops a sound effect: [call, routine, wrapper, sound, pan, when]",
                "note": "The player 0x44ec58 is called only by the four wrappers; 0x44ee6f, which plays sounds given as arguments, is called by nothing (nor is 0x44eacb, except from it).",
                "calls": sound_calls(exe),
            },
            "sound_cells": {
                "title": "Sound state cells in the data section",
                "spans": [[h(lo), h(hi)] for lo, hi in CELL_SPANS],
                "spec": "UI U11.1, .159591",
                "cells": cells,
            },
        },
    }
    data["tables"].update(video_tables(exe))
    picks, players, vcells = check_video(exe)
    data["tables"].update({
        "clip_picks": {
            "title": "Every call of the clip picker 0x42a970 (speaker, situation, variant; -1 = a random clip of the range)",
            "columns": ["call", "routine", "speaker", "situation", "variant", "condition", "shown by"],
            "note": "The calls in 0x4364c0 come only after its own draws are won (0x436518-0x43653a, .247584): until a clip has won in this opening of the dialog an even first-generator number or, failing that, a second one that 5 divides (3 in 5); after that one that 5 divides (1 in 5). Only 0x43665e (an idle clip) comes when the draws are lost: while no clip has won in this opening, for the first entry of the list or while 0x47a860 is set (0x436631-0x436649).",
            "spec": "Assets: Videos .110006 (Triggered by), .276379, .277347, .278074, .278820", "ui": "U11.4",
            "calls": picks,
        },
        "video_calls": {
            "title": "Every call of a routine that plays a movie, by player: [call, routine, arguments, what plays and when]",
            "note": "Each call's pushes are checked by their bytes; a player with another caller, or held as an address, stops the script.",
            "spec": "Assets: Videos .110006, .247584", "ui": "U11.1, U11.4, .160143",
            "players": players,
        },
        "video_cells": {
            "title": "Video state and settings cells: [cell, name, value in the file, holders, what]",
            "note": "holders = relocated dwords that hold the cell's address, every one listed in the script",
            "ui": "U11.1, .101182, .160143",
            "cells": vcells,
        },
        "video_rules": dict(title="How movies are opened, scaled, placed, stepped, repeated and closed (read from the code)",
                            spec="Assets: Videos .110006, .276379", ui="U11.1, U11.4, .101182, .160143",
                            routines=[[h(a), h(e), hs, what] for a, (e, hs, what) in VIDEO_ROUTINES.items()],
                            **video_rules(exe)),
    })
    if amb_holders != sorted(r[1] for r in READERS["ambience_lists"]):
        raise SystemExit("ambience holders")
    return data


def dumps(x, ind=0, limit=170):
    """JSON; a list or object that fits in limit characters goes on one line."""
    one = json.dumps(x, ensure_ascii=False)
    if not isinstance(x, (list, dict)) or len(one) + ind <= limit or not x:
        return one
    pad = " " * (ind + 1)
    if isinstance(x, list):
        return "[\n" + ",\n".join(pad + dumps(v, ind + 1, limit) for v in x) + "\n" + " " * ind + "]"
    return "{\n" + ",\n".join(pad + json.dumps(k, ensure_ascii=False) + ": " + dumps(v, ind + 1, limit)
                              for k, v in x.items()) + "\n" + " " * ind + "}"


def para(text, pid):
    m = re.search(r"^\[[a-z0-9]*\.%s\] (.*)$" % pid, text, re.M)
    return m.group(1) if m else None


def load_units(data_dir):
    with open(os.path.join(data_dir, "units.csv"), encoding="utf-8") as f:
        rows = [r for r in csv.reader(l for l in f if not l.startswith("#"))]
    head = rows[0]
    return [dict(zip(head, r)) for r in rows[1:]]


def expand_names(part, units):
    """'Laser/Fusion Cannon' -> unit types; 'the three warheads' -> class 9."""
    if part == "the three warheads":
        return [int(u["index"]) for u in units if u["class"] == "9"]
    if "/" in part:
        bits = part.split("/")
        last = bits[-1].split(" ")
        suffix = last[-1]
        names = [b + " " + suffix for b in bits[:-1]] + [bits[-1]]
    else:
        names = [part]
    by = {u["name"]: int(u["index"]) for u in units}
    return [by.get(n) for n in names]


def expand_files(spec):
    m = re.fullmatch(r"([a-z]+)(\d)–([a-z]+)(\d)", spec)
    if m:
        return ["%s%d" % (m.group(1), k) for k in range(int(m.group(2)), int(m.group(4)) + 1)]
    return [spec]


def letters(a, b):
    """'hit_a', 'hit_i' -> 9."""
    return ord(b[-1]) - ord(a[-1]) + 1


def check(exe, data, spec_path, ui_path, audio_path, game_dir, data_dir):
    spec = open(spec_path, encoding="utf-8").read()
    ui = open(ui_path, encoding="utf-8").read()
    T = data["tables"]
    S = T["sound_files"]
    base = [base_name(r[1]) for r in S["values"]]
    diffs, n = [], [0]

    def d(where, msg):
        diffs.append("%s: %s" % (where, msg))

    def need(where, text, pattern, why):
        n[0] += 1
        if text is None:
            d(where, "paragraph not found")
            return None
        m = re.search(pattern, text)
        if not m:
            d(where, "no statement '%s' (%s)" % (pattern, why))
        return m

    def same(where, got, want, what):
        n[0] += 1
        if got != want:
            d(where, "%s: document %r, exe %r" % (what, got, want))

    # --- spec: how sounds are played, battle sounds
    p = para(spec, "123644")
    m = need("spec .123644", p, r"sounds by number 0–(\d+)", "sound count")
    if m:
        same("spec .123644", int(m.group(1)) + 1, len(base), "sound numbers")
    p = para(spec, "124376")
    m = need("spec .124376", p, r"One sound per unit type \([^()]*\), only in a watched replay \([^()]*\): (.*?)\. The table also gives the three warheads dpe1", "fire sounds")
    if m:
        units = load_units(data_dir)
        seen = []
        for item in (re.sub(r" \([^()]*\)", "", m.group(1)) + ", the three warheads dpe1").split(", "):
            mm = re.fullmatch(r"(.+) ([a-z]+\d(?:–[a-z]+\d)?)", item)
            if not mm:
                d("spec .124376", "item not understood: %r" % item)
                continue
            types, fl = expand_names(mm.group(1), units), expand_files(mm.group(2))
            if len(fl) == 1:
                fl = fl * len(types)
            if None in types or len(types) != len(fl):
                d("spec .124376", "item not matched to unit types: %r" % item)
                continue
            for t, f in zip(types, fl):
                same("spec .124376", f, base[t - 1], "fire sound of unit type %d (sound %d)" % (t, t - 1))
                seen.append(t)
        fire = [int(u["index"]) for u in units if int(u["index"]) > 0]   # 0x45232f passes type - 1 for every type
        same("spec .124376", sorted(seen), fire, "unit types named")
        top = max(fire) - 1
        need("spec .127452", para(spec, "127452"), r"the firing unit's type less one \(sounds 0–%d, Colonizer col1 included\)" % top, "fire sounds")
        need("UI .98019", para(ui, "98019"), r"Unit type − 1 \(sounds 0–%d\)" % top, "fire sounds")
        same("spec .124376", "col1", base[top], "fire sound of the last unit type")
    p = para(spec, "124164")
    for sound, a_, b_ in ((24, "hit_a", "hit_i"), (25, "die_a", "die_m"), (31, "bldg_a", "bldg_g")):
        need("spec .124164", p, r"[(\s]%s–%s" % (a_, b_), "variants of %d" % sound)
        v = [x for x in S["variants"] if x["sound"] == sound][0]
        same("spec .124164", letters(a_, b_), v["variants"], "variants of sound %d" % sound)
        same("spec .124164", a_, base_name(v["file"]), "file of sound %d" % sound)
    rare = S["variants"][0]["rare"]
    need("spec .124164", p, r"a draw modulo %d; when it is 0, %d of the 32,768 draws, eye_a–eye_c" % (
        rare["one_in"], (32768 + rare["one_in"] - 1) // rare["one_in"]), "rare hit")
    same("spec .124164", letters("eye_a", "eye_c"), rare["variants"], "eye variants")
    same("spec .124164", "eye_a", base_name(rare["file"]), "rare file")
    for pid, pat in (("124820", r"hit_a–hit_i at random \(1% eye_a–eye_c\)"), ("125096", r"die_a–die_m at random"),
                     ("125263", r"bldg_a–bldg_g at random")):
        need("spec ." + pid, para(spec, pid), pat, "variant names")
    for pid, names in (("124898", ["tankhitr", "tankhitt"]), ("124999", ["bldghitr", "bldghitt"]), ("125187", ["tankdie"]),
                       ("125236", ["missle"]), ("125317", ["mindblas", "mindblah"]), ("125369", ["mindcons", "mindconh"])):
        for nm in names:
            if need("spec ." + pid, para(spec, pid), r"\b%s\b" % nm, "file name"):
                same("spec ." + pid, True, nm in base, "%s in the sound table" % nm)
    p = para(spec, "125423")
    need("spec .125423", p, r"berz_a–berz_e by a draw modulo 5, and berz_f–berz_j instead when a second draw modulo 50 is 0", "cries")
    same("spec .125423", ["berz_" + c for c in "abcdefghij"], base[36:46], "battle cries 36-45")
    p = para(spec, "125594")
    need("spec .125594", p, r"jugg_a–jugg_c at random", "jugg")
    same("spec .125594", ["jugg_a", "jugg_b", "jugg_c"], base[46:49], "jugg 46-48")
    # --- ambience
    L = T["ambience_lists"]["lists"]
    flags = T["loop_flags"]["values"]
    for k, pid in enumerate(("126197", "126261", "126376", "126511")):
        p = para(spec, pid)
        m = need("spec ." + pid, p, r"^\| %d \| [^|]+ \| ([^|]+) \|$" % (k + 1), "list %d contents" % (k + 1))
        if not m:
            continue
        want = {}
        for item in m.group(1).split(", "):
            mm = re.fullmatch(r"(\d+) silence", item)
            if mm:
                want["silence"] = want.get("silence", 0) + int(mm.group(1))
                continue
            mm = re.fullmatch(r"([a-z]+)_(\d)–\1_(\d) once each", item)
            if mm:
                for i in range(int(mm.group(2)), int(mm.group(3)) + 1):
                    want["%s_%d" % (mm.group(1), i)] = want.get("%s_%d" % (mm.group(1), i), 0) + 1
                continue
            mm = re.fullmatch(r"([a-z]+_\d)(?: ×(\d+))?", item)
            if mm:
                want[mm.group(1)] = want.get(mm.group(1), 0) + int(mm.group(2) or 1)
                continue
            d("spec ." + pid, "item not understood: %r" % item)
        got = {}
        for e in L[k]["entries"]:
            key = "silence" if e == SILENCE else e[1]
            got[key] = got.get(key, 0) + 1
        same("spec ." + pid, want, got, "list %d" % (k + 1))
    # the list choice: thresholds and families from the bytes of 0x44efd4, names from buildings.csv
    with open(os.path.join(data_dir, "buildings.csv"), encoding="utf-8") as f:
        brows = list(csv.reader(l for l in f if not l.startswith("#")))
    fam = {}
    for r in brows[1:]:
        fam.setdefault(int(r[5]), []).append(r[1])
    same("buildings.csv", ["Surface Mine", "Mantle Drill", "Sub Space Magnet", "Nuclear Plant", "Fusion Plant", "Anti Matter Plant",
                           "Art Complex", "Factory", "Automated Factory", "Robotic Factory", "Replication Station"],
         fam[2] + fam[3] + fam[4], "buildings of families 2, 3 and 4 (mines, power plants and Art Complex, factories)")
    for pid, pat in (("126197", r"^\| 1 \| Fewer than 3 buildings \|"), ("126261", r"^\| 2 \| 3–4 buildings \|"),
                     ("126376", r"^\| 3 \| 5 or more buildings \|"),
                     ("126511", r"^\| 4 \| 8 or more buildings and at least one finished mine, power plant, Art Complex or factory \(families 2, 3 and 4; 0x44efd4\) \|")):
        need("spec ." + pid, para(spec, pid), pat, "list choice")
    used = {e[0] for l in L for e in l["entries"] if e != SILENCE}
    p = para(spec, "126730")
    need("spec .126730", p, r"truck and construction sounds are in the sound table but in no list", "not in lists")
    same("spec .126730", [], sorted(base[x] for x in used if base[x].startswith(("truck", "constr"))), "truck or constr in a list")
    p = para(spec, "125716")
    need("spec .125716", p, r"three ambience slots run at once", "3 slots")
    need("spec .125716", p, r"Looping sounds \(birds, traffic 1 and 3, people, industry\)", "loop sounds")
    loop_used = sorted({base[x] for x in used if flags[x]})
    once_used = sorted({base[x] for x in used if not flags[x]})
    same("spec .125716", True, all(re.match(r"(birds|traf_[13]|people|indust)", b) for b in loop_used), "looping list sounds: %s" % loop_used)
    same("spec .125716", ["traf_2"], once_used, "list sounds that play once")
    # --- music
    M = [base_name(r[1]).upper() for r in T["music_files"]["values"]]
    need("spec .126848", para(spec, "126848"), r"TITLE1–4", "titles")
    same("spec .126848", ["TITLE%d" % i for i in range(1, 5)], M[21:25], "title tracks 21-24")
    need("spec .127114", para(spec, "127114"), r"COMBAT1–3", "combat")
    same("spec .127114", ["COMBAT%d" % i for i in range(1, 4)], M[25:28], "combat tracks 25-27")
    p = para(spec, "127218")
    m = need("spec .127218", p, r"Race theme files: (.*) \(music file table 0x4a0438, entries 0-20\)\.$", "race themes")
    if m:
        for r, item in enumerate(m.group(1).split(", ")):
            mm = re.fullmatch(r"(.+) (\S+?)(_?)1–3", item)
            if not mm:
                d("spec .127218", "item not understood: %r" % item)
                continue
            same("spec .127218", RACES[r], mm.group(1), "race %d" % r)
            same("spec .127218", [mm.group(2) + mm.group(3) + str(i) for i in (1, 2, 3)], M[3 * r:3 * r + 3], "race %d tracks" % r)
    need("spec .128021", para(spec, "128021"), r"\| 0x4a0438 \| Music file table, 28 entries \(race × 3 \+ track, then titles, then combat\) \|", "code map")
    # --- never played, code map
    p = para(spec, "127385")
    need("spec .127385", p, r"constr_6\.wav: its slot in the sound table points to dpe1 instead", "constr_6")
    same("spec .127385", ["constr_5", "dpe1", "constr_7"], base[73:76], "sounds 73-75")
    p = para(spec, "127452")
    need("spec .127452", p, r"constr_1–5, 7, 8 and truck_1–3: in the sound table", "never played")
    for nm in ["constr_%d" % i for i in (1, 2, 3, 4, 5, 7, 8)] + ["truck_%d" % i for i in (1, 2, 3)]:
        same("spec .127452", True, nm in base, "%s in the sound table" % nm)
    need("spec .127809", para(spec, "127809"), r"\| 0x4a0280 \| Sound file table, %d entries" % len(base), "code map")
    need("spec .127872", para(spec, "127872"), r"\| 0x4a03e0 \| Per-sound flag: loop with fade", "code map")
    need("spec .127926", para(spec, "127926"), r"\| 0x4a04c0, 0x4a0540, 0x4a05c0, 0x4a0640 \| Ambience lists 1–4 \(32 entries; −6000 = 6 s silence\)", "code map")
    # --- UI U11.3: 'n name' statements
    rows = {pid: para(ui, pid) for pid in ("97594", "98019", "98098", "98193", "98353", "98447", "98535", "98630", "98730", "97918")}
    for pid, pairs in (("97594", [(18, "frt1")]), ("98098", [(32, "mindblas"), (33, "mindcons")]),
                       ("98193", [(24, "hit"), (26, "tankhitr"), (27, "tankhitt")]), ("98353", [(29, "bldghitr"), (30, "bldghitt")]),
                       ("98447", [(31, "bldg")]), ("98535", [(25, "die"), (28, "tankdie")]), ("98730", [(49, "bldghitt")])):
        for num, nm in pairs:
            if need("UI ." + pid, rows[pid], r"\b%d %s\b" % (num, nm), "sound number"):
                same("UI ." + pid, True, base[num] == nm or base[num] == nm + "_a", "sound %d is %s" % (num, nm))
    need("UI .97594", rows["97594"], r"birds 53 and 54 stopped", "birds")
    same("UI .97594", ["birds_1", "birds_2"], base[53:55], "sounds 53, 54")
    need("UI .98630", rows["98630"], r"46–48 jugg loop", "jugg")
    need("UI .97918", rows["97918"], r"Battle cries 36–45", "cries")
    # --- step 2: rules and calls
    R = T["sound_rules"]
    amb = R["ambience"]
    m = re.search(r"up to (\d+)", R["channels"]["opened"])
    top = int(m.group(1)) - 2
    p = para(spec, "123776")
    need("spec .123776", p, r"Up to %s channels are opened \(Exe, 0x44eb29\)\. Channel 0 plays music; sound effects and ambience use channels 1 to the number opened less 2, so 1–%d when all %s open \(0x44e89d-0x44e8b6;[^)]*\), taking an idle one that last held the same sound, then an unused one, then any other idle one \(0x44e885\)\. When all of them are playing, the new sound is not played; nothing playing is cut off" % (
        m.group(1), top, m.group(1)), "channels")
    lo, hi = R["pitch"]["range_percent"]
    p = para(spec, "123867")
    need("spec .123867", p, r"Battle sounds and the settlement ambience sounds play at a random %d–%d%% of normal speed \(%d \+ a first-generator draw modulo %d, made on every call even when the sound then does not start, Formulas 30; 0x44edba, 0x44ede2, and 0x45290f for the Juggernaut loop\)" % (
        lo, hi, lo, hi - lo + 1), "pitch")
    need("spec .123867", p, r"the playback rate is that percentage of 11,025 Hz \(0x44ed55\)", "rate")
    same("spec .123867", "q x 11025 / 100", R["player"]["rate_hz"], "rate")
    need("spec .123867", p, r"The defense test-fire in the settlement view \(frt1, 0x44eda3\) plays at normal speed\.", "frt1")
    p = para(spec, "125716")
    need("spec .125716", p, r"three ambience slots run at once", "slots")
    same("spec .125716", 3, amb["slots"], "slots")
    need("spec .125716", p, r"random entry from the active list of %d" % (int(amb["draw"].split("& ")[1].split(" ")[0]) + 1), "draw")
    need("spec .125716", p, r"or %d seconds of silence" % (amb["silence_ms"] // 1000), "silence")
    need("spec .125716", p, r"fade up %d%% per update to full volume, hold for %d–%d seconds, then fade out %d%% per update and stop" % (
        amb["fade_in_step"], amb["hold_ms"][0] // 1000, (amb["hold_ms"][1] + 1) // 1000, -amb["fade_out_step"]), "fade")
    need("spec .125716", p, r"waits %d–%d seconds \(1,000 ms \+ a first-generator draw modulo 2,000\)" % (
        amb["wait_after_end_ms"][0] // 1000, (amb["wait_after_end_ms"][1] + 1) // 1000), "wait")
    same("spec .125716", [32, 64, 95], amb["pans"], "pans left, centre, right")
    need("spec .125716", p, r"placed at random left, center or right", "pan")
    Mu = R["music"]
    need("spec .126848", para(spec, "126848"), r"TITLE1–4 at random \([^()]*\) \(%d Hz stereo, 0x44ef40\)" % Mu["title"]["rate"], "title rate")
    p = para(spec, "126918")
    need("spec .126918", p, r"60% track 1, 30% track 2, 10% track 3", "weights")
    same("spec .126918", "random number mod 10: 9 or more track 3, 6 or more track 2, else track 1", Mu["race"]["choice"], "race track choice")
    need("spec .126918", p, r"waits 0–75 seconds \(a random multiple of 15\)", "wait")
    same("spec .126918", "after a race track ends: (random number mod 6) x 15000 before the next", Mu["race"]["wait_ms"], "race wait")
    need("spec .126918", p, r"\(%d Hz mono, 0x44ef63\)" % Mu["rate_other"], "rate")
    need("spec .127114", para(spec, "127114"), r"COMBAT1–3 at random \(%d Hz mono\)" % Mu["rate_other"], "rate")
    p = para(spec, "125423")
    need("spec .125423", p, r"berz_f–berz_j instead when a second draw modulo 50 is 0 \(656 of the 32,768 draws, about 2%\), centered, each at random pitch", "cries")
    same("spec .125423", "random number mod 5, plus 5 when a second random number mod 50 is 0", R["battle_cries"]["cry"], "cry")
    need("spec .125594", para(spec, "125594"), r"jugg_a–jugg_c at random, pitch 85–114%, placed by its position; at most two loops play at once", "jugg")
    dth = dict(R["death_sounds"]["by_class"])
    for pid, pat, classes, snd in (
            ("125096", r"Unit destroyed: infantry \(Militia included\), Sea Transport, Command Corps, Scout or Colonizer \(0x452b50, by unit class;[^|]*\) \| die_a–die_m", [1, 4, 6, 7, 8], 25),
            ("125187", r"Unit destroyed: artillery, aircraft or warship \(Shockwave Dreadnought, Shockwave Carrier\) \([^()]*\), or a warhead shot down before it explodes \([^()]*\) \| tankdie", [2, 3, 5], 28),
            ("125236", r"Warhead explodes \([^()]*\) \| missle", [9], 50)):
        need("spec ." + pid, para(spec, pid), pat, "death sound")
        same("spec ." + pid, [snd] * len(classes), [dth[c] for c in classes], "death sound of classes %s" % classes)
    p = para(spec, "125263")
    need("spec .125263", p, r"a destroyed fortification unit \(Laser, Energy, Anti Matter Defense\), the same for its building after its own death sound \(0x42cf85\)", "fort")
    same("spec .125263", 31, dth[10], "death sound of fortifications")
    p = para(spec, "127452")
    need("spec .127452", p, r"a hit sound \(24, 26, 27, 34 or 35\), a death sound by class \(25, 28, 31 or 50\), a battle cry \(36–45\), a Juggernaut loop \(46–48\) or an ambience list entry, and the one routine that takes sound numbers as arguments \(0x44ee6f\) is never called", "played")
    hit = sorted(set(int(x) for x in re.findall(r"\b(\d\d)\b", R["hit_choice"]["rule"])) - {16})
    same("spec .127452", [24, 26, 27, 34, 35], hit, "hit sounds")
    same("spec .127452", [25, 28, 31, 50], sorted(set(dth.values())), "death sounds")
    # every sound number some call or list can reach; the never-played files of .127452 must be outside it
    played = set(range(0, 24)) | {18, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 49, 50} | set(range(36, 49)) | used
    played_files = {base[x] for x in played} | {"eye_a"}
    for nm in ["constr_%d" % i for i in (1, 2, 3, 4, 5, 7, 8)] + ["truck_%d" % i for i in (1, 2, 3)]:
        same("spec .127452", False, nm in played_files, "%s played" % nm)
    same("sound_calls", sorted({c[3] for c in data["tables"]["sound_calls"]["calls"] if isinstance(c[3], int)}), [18, 29, 30, 31, 32, 33, 49, 53, 54], "fixed sound numbers")
    # UI U11.1, U11.2, U11.3 addresses
    need("UI .94982", para(ui, "94982"), r"\| 0x44ec58 \(0x47fad4\) \|", "effects off")
    need("UI .95073", para(ui, "95073"), r"\| 0x44f5a3, 0x44e6e2 \(0x47fad0\) \|", "music off")
    need("UI .95201", para(ui, "95201"), r"sound volume \(0x47fb40\), music at the music volume \(0x47fb3c\)", "volumes")
    need("UI .96269", para(ui, "96269"), r"Up to %s channels are opened at start-up \(0x44eb29\)\. Channel 0 plays music; effects and ambience use channels 1 to the number opened less 2, so 1–%d when all %s open" % (m.group(1), top, m.group(1)), "channels")
    from computer_players import calls_of
    for pid, pat, rt in (("96723", r"Title \(mode 1\): TITLE1–4 \| 0x44f579 at start-up after the intro videos \(0x4430a3\)", 0x44F579),
                         ("96910", r"Race theme \(mode 2\) \| 0x44f52c when a game starts or loads \(0x443174\) and when a battle report closes \(0x452f8e\)", 0x44F52C),
                         ("97067", r"Combat \(mode 3\): COMBAT1–3 \| 0x44f557 at battle start \(0x452f4a\)", 0x44F557)):
        need("UI ." + pid, para(ui, pid), pat, "music mode")
        want = sorted(int(x, 16) for x in re.findall(r"\((0x[0-9a-f]+)\)", pat.replace("\\", "")))
        same("UI ." + pid, want, sorted(calls_of(exe, rt)), "calls of %s" % h(rt))
    stops = sorted(c for c in calls_of(exe, 0x44F592) if not 0x44F52C <= c < 0x44F592)
    need("UI .96835", para(ui, "96835"), r"0x44f592 at 0x4417a5", "music stop")
    need("UI .97154", para(ui, "97154"), r"0x44f592 at 0x440fd0", "music stop")
    same("UI .96835/.97154", [0x440FD0, 0x4417A5], stops, "outside calls of 0x44f592")
    u113 = " ".join(filter(None, (para(ui, pid) for pid in ("97594", "97918", "98019", "98098", "98193", "98353", "98447", "98535", "98630", "98730"))))
    for c in data["tables"]["sound_calls"]["calls"]:
        if c[5] == "never" or c[2] == "play_ambience":
            continue
        n[0] += 1
        named = {"0x421da2": "opcode 11 at 0x421da0 (0x44eda3, 0x44f6c5)", "0x421da9": "opcode 11 at 0x421da0 (0x44eda3, 0x44f6c5)",
                 "0x421db0": "opcode 11 at 0x421da0 (0x44eda3, 0x44f6c5)"}.get(c[0], c[0])   # the UI names the opcode's block
        if named not in u113:
            d("UI U11.3", "call %s (%s) not named" % (c[0], c[1]))
    # --- audio.json
    A = json.load(open(audio_path, encoding="utf-8"))
    same("audio.json soundTable", len(base), len(A["soundTable"]), "entries")
    for e in A["soundTable"]:
        i = e["index"]
        same("audio.json soundTable", base_name(e["file"]), base[i], "file of sound %d" % i)
        same("audio.json soundTable", bool(flags[i]), e["loopWithFadeIn"], "loop flag of sound %d" % i)
    for e in A["soundTable"]:
        i, txt = e["index"], " ".join(e["uses"])
        n[0] += 1
        if (i in played) == txt.startswith(("No trigger found", "Not played by its number")):
            d("audio.json soundTable", "sound %d %s, uses %r" % (i, "is played" if i in played else "is never played by number", txt))
        if "not fully traced" in txt:
            d("audio.json soundTable", "sound %d still says 'not fully traced'" % i)
    for k, pat in (("pitch", r"^Battle sounds and settlement ambience sounds play at a random 85%-114% of normal speed \(rate = that % of 11025 Hz\); the settlement defense test-fire \(frt1\) plays at 100%$"),
                   ("pan", r"^Battle sounds are panned left/right by the source x position on the battle screen \(0 left - 127 right\); ambience is placed left, centre or right at random; others centred$")):
        need("audio.json playback." + k, A["playback"][k], pat, "same rule as the spec")
    need("audio.json ambience.rule", A["ambience"]["rule"], r"then fade out 4% per update and stop\. Other entries play once\. When a sound has ended the slot waits 1-3 s before it draws again\. Ambience sounds play at a random 85%-114% pitch\.", "fade, wait, pitch")
    for k, (sound, cnt) in (("hit_a", (24, 9)), ("die_a", (25, 13)), ("bldg_a", (31, 7))):
        mm = re.search(r"\((\d+)\)", A["randomVariants"][k])
        same("audio.json randomVariants", cnt, int(mm.group(1)) if mm else None, "variants of " + k)
    for k in range(4):
        want = ["silence 6s" if e == SILENCE else e[1] + ".wav" for e in L[k]["entries"]]
        same("audio.json ambience", want, A["ambience"]["lists"]["list%d" % (k + 1)], "list %d" % (k + 1))
    same("audio.json music", sorted(x + ".RAW" for x in M), sorted(A["music"]["files"]), "music files")
    for where, text, pat in (
            ("audio.json ambience.listChoice", A["ambience"]["listChoice"],
             r"^List 4 if the settlement has 8\+ buildings and at least one finished mine, power plant, Art Complex or factory \(families 2, 3 and 4\); else list 3 if 5\+ buildings; else list 2 if 3\+ buildings; else list 1\.$"),
            ("audio.json playback.channels", A["playback"]["channels"],
             r"^8 sound channels: channel 0 plays music, 1-6 effects and ambience; when all six are busy the new sound is not played \(nothing playing is cut off\)$")):
        need(where, text, pat, "same rule as the spec")
    for k, v in A["codeMap"].items():
        if k in ("0x4a0280", "0x4a03e0", "0x4a0438"):
            same("audio.json codeMap", True, k in (S["address"], T["loop_flags"]["address"], T["music_files"]["address"]), k)
    # --- the game folder
    present = {}
    for sub in ("WAV", "MUSIC"):
        for f in os.listdir(os.path.join(game_dir, sub)):
            present[(sub + "\\" + f).upper()] = False
    names = [r[1] for r in S["values"]] + [r[1] for r in T["music_files"]["values"]]
    for v in S["variants"]:
        names += v["names"] + v.get("rare", {}).get("names", [])
    for nm in names:
        n[0] += 1
        if nm.upper() not in present:
            d("game folder", "%s not found" % nm)
        else:
            present[nm.upper()] = True
    n[0] += 1
    unnamed = sorted(k for k, v in present.items() if not v)
    if unnamed != NOT_NAMED:
        d("game folder", "files no name reaches: %s, listed %s" % (unnamed, NOT_NAMED))
    video_check(data, spec, ui, game_dir, d, need, same, n)
    check_video_docs(exe, data, spec, ui, d, need, same, n)
    print("audio_video.py --check: %d statements, %d differences" % (n[0], len(diffs)))
    for x in diffs:
        print("  " + x)
    return 1 if diffs else 0


# ---------------------------------------------------------------- video (step 3)
def s16(exe, a):
    return struct.unpack("<h", exe.read(a, 2))[0]


def s32(exe, a):
    return struct.unpack("<i", exe.read(a, 4))[0]


def pointer(exe, a, what):
    if a not in fixups(exe):
        raise SystemExit("%s: %s is not in the relocation table" % (what, h(a)))
    return u32(exe, a)


def ranges_at(exe, base, n):
    out = []
    for i in range(n):
        f, l = s32(exe, base + 8 * i), s32(exe, base + 8 * i + 4)
        if not 0 <= f <= l < N_CLIPS:
            raise SystemExit("range %s entry %d: %d-%d" % (h(base), i, f, l))
        out.append([f, l])
    return out


def video_tables(exe):
    clips = []
    for i in range(N_CLIPS):
        a = CLIPS + 8 * i
        cnt, p, t = s16(exe, a), pointer(exe, a + 2, "clip %d" % i), s16(exe, a + 6)
        if cnt != 0:
            raise SystemExit("clip %d play count %d in the exe" % (i, cnt))
        clips.append([i, exe.cstr(p), h(p), t])
    names_lo = min(int(c[2], 16) for c in clips)
    if names_lo != CLIPS + 8 * N_CLIPS:
        raise SystemExit("clip names do not follow the table")
    race = [ranges_at(exe, RACE_RANGES + 56 * s, 7) for s in range(N_SIT)]
    sk, na = ranges_at(exe, SK_RANGES, N_SK), ranges_at(exe, NA_RANGES, N_NA)
    if exe.read(RANGES_END, 24) != bytes(24):
        raise SystemExit("the two records after the Oolan ranges are not zero")
    cov = set()
    for row in race + [sk, na]:
        for f, l in (row if isinstance(row[0], list) else [row]):
            cov.update(range(f, l + 1))
    for f, l in sk + na:
        cov.update(range(f, l + 1))
    help_ = sorted({s16(exe, HELP_TREE + 28 * i + 6) for i in range(N_HELP)} - {0})
    tut = sorted({s16(exe, TUTORIAL + 10 * i + 6) for i in range(1, N_TUT)})   # record 0 (clip 0) is never shown
    only_show = [i for i in range(N_CLIPS) if i not in cov and i not in help_ and i not in tut]
    movies = []
    for b in RACE_MOVIES:
        movies.append([[r, exe.cstr(pointer(exe, b + 4 * r, "race movie")), h(u32(exe, b + 4 * r))] for r in range(7)])
    cd = [[i, exe.cstr(pointer(exe, CD_MOVIES + 8 * i, "cd movie")), u32(exe, CD_MOVIES + 8 * i + 4),
           h(u32(exe, CD_MOVIES + 8 * i))] for i in range(N_CD)]
    return {
        "video_clips": {
            "address": h(CLIPS), "element": "8-byte record", "shape": [N_CLIPS],
            "title": "Video clip table: clip -> Smacker file (folder\\name, '.SMK' added by the player; VICT and DEFEAT get H or L by the video size) and transcript string (RT_STRING, 0 = none)",
            "fields": ["+0 int16 play count (0 in the exe; raised by 0x42ad8b, read by 0x42aa11)", "+2 pointer to the name", "+6 int16 transcript string"],
            "columns": ["clip", "file", "name address", "transcript string"],
            "readers": check_readers(exe, "clips", CLIPS, CLIPS + 8 * N_CLIPS),
            "spec": "Assets: Videos .109126, .122535, code map .120248", "ui": "U11.4",
            "values": clips,
        },
        "clip_ranges": {
            "address": h(RACE_RANGES), "element": "int32 pair (first clip, last clip)",
            "title": "Clip ranges by speaker and situation: races [situation][race], Skirineen [situation], Oolan [situation]",
            "readers": check_readers(exe, "clip_ranges", RACE_RANGES, RANGES_END),
            "spec": "Assets: Videos .110006, .113465, .278820, code map .120353-.120491",
            "races": {"address": h(RACE_RANGES), "shape": [N_SIT, 7], "values": race},
            "skirineen": {"address": h(SK_RANGES), "shape": [N_SK], "values": sk},
            "oolan": {"address": h(NA_RANGES), "shape": [N_NA], "values": na,
                      "situations": ["0 idle", "1 LOOP", "2 OPEN", "3 EXIT", "4 head", "5 tail"]},
            "after": "0x478e8c and 0x478e98: two 12-byte zero records (0x42ad8b, 0x42aefc copy them into locals); not ranges",
        },
        "clip_reach": {
            "title": "Clips played by number rather than by a range",
            "help": {"from": "help tree 0x47d9a0, 216 entries of 28 bytes, w+6 (0x43b4d7; 1353 = random NOPEN clip)", "clips": help_},
            "tutorial": {"from": "tutorial records 0x499c3c, 52 of 10 bytes, w+6 (0x44d2cf); record 0 (clip 0) is never shown", "clips": tut},
            "show_video_only": {"note": "in no range and no help or tutorial record: only Show Video (0x42b5d8, cheat TOUCHE) plays them", "clips": only_show},
        },
        "race_movies": {
            "address": h(RACE_MOVIES[0]), "element": "pointer to text", "shape": [7],
            "title": "Race movie for Select Your Race (race order)",
            "readers": check_readers(exe, "race_movies", RACE_MOVIES[0], RACE_MOVIES[0] + 28),
            "spec": "Assets: Videos .115540", "ui": "U6.1, .99198", "values": movies[0],
        },
        "race_movies_2": {
            "address": h(RACE_MOVIES[1]), "element": "pointer to text", "shape": [7],
            "title": "Race movie for Select Your Landing Site (race order; the same names, its own copies)",
            "readers": check_readers(exe, "race_movies_2", RACE_MOVIES[1], RACE_MOVIES[1] + 28),
            "spec": "Assets: Videos .115540", "values": movies[1],
        },
        "cd_check_movies": {
            "address": h(CD_MOVIES), "element": "(pointer to text, uint32 size)", "shape": [N_CD],
            "title": "CD check: one movie at random, its size on the CD must match",
            "columns": ["i", "file", "size", "name address"],
            "readers": check_readers(exe, "cd_check", CD_MOVIES, CD_MOVIES + 8 * N_CD),
            "spec": "CD check (0x42fc40)", "values": cd,
        },
    }


# Clip-table names whose file is not in the game folder, and SMK files no table of this file names (spec .122380).
MISSING_CLIP_FILES = ["CH\\CBRAGU", "CH\\CTRIBA", "CY\\YTRIBA", "HU\\HANNOA", "HU\\HANNOB", "HU\\HTRIBA", "MA\\MTRIBA",
                      "MISC\\NHEADA", "MISC\\NTAILA", "RE\\RTRIBA", "SK\\SSSSSA", "SK\\SSSSSB", "SK\\SSSSSC", "TA\\TANNOA",
                      "TA\\TTRIBA", "UV\\UTRIBA"]
SMK_NAMED_ELSEWHERE = ["MISC\\INTRO1H.SMK", "MISC\\INTRO1L.SMK", "MISC\\INTRO2H.SMK", "MISC\\INTRO2L.SMK", "MISC\\START.SMK"]
SMK_NOT_NAMED = ["HU\\HVICTA.SMK", "MA\\MVICTA.SMK", "NA\\NSESPC.SMK", "TA\\TVICTA.SMK", "UV\\UVICTA.SMK"]
VIDEO_DIRS = ["CH", "CY", "HU", "MA", "RE", "TA", "UV", "SK", "NA", "MISC"]


def expand_smk(text):
    """'MISC SIDLEA–E, SHIREQ' -> ['SIDLEA', ..., 'SIDLEE', 'SHIREQ'] (folder words dropped)."""
    out = []
    for tok in text.split(", "):
        tok = tok.split(" ")[-1]
        m = re.fullmatch(r"([A-Z_]+?)([A-Z])–([A-Z])", tok)
        if m:
            out += [m.group(1) + chr(c) for c in range(ord(m.group(2)), ord(m.group(3)) + 1)]
        else:
            out.append(tok)
    return out


def video_check(data, spec, ui, game_dir, d, need, same, n):
    T = data["tables"]
    clips = T["video_clips"]["values"]
    nm = [c[1] for c in clips]
    short = [x.split("\\")[-1] for x in nm]
    R = T["clip_ranges"]
    race, sk, na = R["races"]["values"], R["skirineen"]["values"], R["oolan"]["values"]
    # code map
    need("spec .120248", para(spec, "120248"), r"^\| 0x4a7724 \| Video clip table, 8-byte entries \(count, file name, transcript string number\), 1,464 entries \|$", "clip table")
    same("spec .120248", 1464, len(clips), "clips")
    need("spec .120353", para(spec, "120353"), r"^\| 0x47853c \| Race advisor situation ranges: %d situations × 7 races, first and last clip index \|$" % len(race), "race ranges")
    need("spec .120447", para(spec, "120447"), r"^\| 0x478dfc \| Skirineen situation ranges \(%d\) \|$" % len(sk), "Skirineen ranges")
    need("spec .120491", para(spec, "120491"), r"^\| 0x478e5c \| Narrator situation ranges \(%d\) \|$" % len(na), "Oolan ranges")
    # transcripts
    p = para(spec, "122535")
    t = [c[3] for c in clips if c[3]]
    need("spec .122535", p, r"string numbers %d–%d\)" % (min(t), max(t)), "transcript strings")
    need("spec .122535", p, r"%d clips hold 0 \(no transcript\)" % (len(clips) - len(t)), "no transcript")
    # race situation table
    rows = re.findall(r"^\[\.(\d+)\] \| (\d+) \| [^|]+ \| ([^|]+) \| ([\d/]+) \| .* \|$",
                      spec.split("{table .110005}")[1].split("\n#")[0], re.M)
    same("spec .110006", list(range(len(race))), [int(r[1]) for r in rows], "situations in the table")
    for pid, s, code, counts in rows:
        s = int(s)
        if s >= len(race):
            continue
        rr = race[s]
        same("spec ." + pid, [l - f + 1 for f, l in rr], [int(x) for x in counts.split("/")], "clips per race, situation %d" % s)
        names = [[short[i] for i in range(f, l + 1)] for f, l in rr]
        codes = sorted({x[1:5] for r_ in names for x in r_})
        if s in (0, 1, 2):
            v = sorted({x[5:] for x in names[0]})
            want = "MISC <letter>%s%s" % (codes[0], v[0] + ("–" + v[-1] if len(v) > 1 else ""))
            same("spec ." + pid, True, all(nm[i].startswith("MISC\\") for f, l in rr for i in range(f, l + 1)), "folder MISC, situation %d" % s)
        elif s == 34:
            want = "MISC DEFEATH/L" if {nm[i] for f, l in rr for i in range(f, l + 1)} == {"MISC\\DEFEAT"} else "?"
        elif s == 15:
            want = ", ".join("%s %s–%s" % (c, min(x[5:] for x in names[0] if x[1:5] == c), max(x[5:] for x in names[0] if x[1:5] == c)) for c in ("CURR", "TECH"))
            same("spec ." + pid, ["CURR", "TECH"], codes, "codes, situation 15")
        elif s == 12:
            want = " / ".join(sorted(codes, reverse=True)) + " mixed"
        elif s == 25:
            want = "3 picked clips per race" if all(l - f + 1 == 3 for f, l in rr) else "?"
        else:
            want = codes[0] if len(codes) == 1 else "/".join(codes)
        same("spec ." + pid, code, want, "code, situation %d" % s)
    # Skirineen
    rows = re.findall(r"^\[\.(\d+)\] \| (\d+) \| [^|]+ \| ([^|]+) \|$", spec.split("{table .113464}")[1].split("\n[.278074]")[0], re.M)
    same("spec .113465", list(range(len(sk))), [int(r[1]) for r in rows], "Skirineen situations")
    for pid, s, files in rows:
        f, l = sk[int(s)]
        same("spec ." + pid, expand_smk(files), short[f:l + 1], "Skirineen situation %s clips" % s)
    # Oolan
    want = ["IDLE", "LOOP", "OPEN", "EXIT", "HEAD", "TAIL"]
    same("spec .278820", want, [short[f][1:5] for f, l in na], "Oolan situation codes")
    need("spec .115091", para(spec, "115091"), r"Narrator idle loops are MISC NIDLEA–E\.", "Oolan idle")
    same("spec .115091", ["NIDLE" + c for c in "ABCDE"], short[na[0][0]:na[0][1] + 1], "Oolan idle clips")
    for code, pat in (("OPEN", r": 2 \(NOPEN\)"), ("EXIT", r"3 \(NEXIT\)"), ("LOOP", r"1 \(NLOOP\)")):
        need("spec .278820", para(spec, "278820"), pat, "Oolan situation numbers")
    rows = re.findall(r"^\[\.(\d+)\] \| ([A-Z]+) \| [^|]+ \| ([^|]+) \|$", spec.split("{table .113961}")[1].split("\n[.115091]")[0], re.M)
    for pid, code, files in rows:
        got = [x for x in short if x.startswith("N" + code) and len(x) == len(code) + 2]
        same("spec ." + pid, expand_smk(files.split(" (")[0]), got, "Oolan %s clips" % code)
    # reach
    Rc = T["clip_reach"]
    only = Rc["show_video_only"]["clips"]
    lab = lambda i: "%d %s" % (i, short[i])
    sent = ("%d clips are in no situation range and no help or tutorial record, so only Show Video (cheat TOUCHE) plays them: %s."
            % (len(only), ", ".join(lab(i) for i in only)))
    p = para(spec, "122380")
    n[0] += 1
    if p is None or sent not in p:
        d("spec .122380", "no sentence %r" % sent)
    # game folder
    disk = {}
    for sub in VIDEO_DIRS:
        for f in os.listdir(os.path.join(game_dir, sub)):
            disk[(sub + "\\" + f).upper()] = False
    need("spec .109126", para(spec, "109126"), r"^All %s Smacker videos" % format(len(disk), ","), "file count")
    missing = []
    for x in sorted(set(nm)):
        n[0] += 1
        c = [x + ".SMK"] if (x + ".SMK").upper() in disk else [x + "H.SMK", x + "L.SMK"]
        if all(k.upper() in disk for k in c):
            for k in c:
                disk[k.upper()] = True
        else:
            missing.append(x)
    same("game folder", MISSING_CLIP_FILES, missing, "clip names with no file")
    for t_ in ("race_movies", "race_movies_2"):
        for r, f, a in T[t_]["values"]:
            n[0] += 1
            if f.upper() in disk:
                disk[f.upper()] = True
            else:
                d("game folder", "%s not found" % f)
    for i, f, size, _ in T["cd_check_movies"]["values"]:
        n[0] += 1
        path = os.path.join(game_dir, f.replace("\\", "/"))
        if not os.path.exists(path) or os.path.getsize(path) != size:
            d("game folder", "CD check movie %s: size %s, table %d" % (f, os.path.getsize(path) if os.path.exists(path) else None, size))
    rest = sorted(k for k, v in disk.items() if not v)
    same("game folder", sorted(SMK_NAMED_ELSEWHERE + SMK_NOT_NAMED), rest, "SMK files no table names")
    sent = ("%d entries name a file that is not in the game folder" % len(missing))
    n[0] += 1
    if p is None or sent not in p or not all(x.split("\\")[-1] in p for x in missing + [y.split("\\")[-1][:-4] for y in SMK_NOT_NAMED]):
        d("spec .122380", "missing or unnamed files not all stated (%s)" % sent)
    # race movies
    same("race_movies", [x[1] for x in T["race_movies"]["values"]], [x[1] for x in T["race_movies_2"]["values"]], "the two race movie tables")
    p = para(spec, "115540")
    need("spec .115540", p, r"^\| %s \|" % ", ".join(x[1].split("\\")[-1][:-4] for x in T["race_movies"]["values"]), "race movies")
    need("spec .115540", p, r"0x45c6c7", "landing site")
    need("UI .99198", para(ui, "99198"), r"RACE_CH … RACE_UV in control 17 \(table 0x4af1b4\)", "race movie")


# Files of the game's WAV and MUSIC folders that no name of the exe reaches (spec .127385).
# Routines read by hand (sessions 25, 33, 40, 41, 53 and 102), each checked by a SHA-256 of its bytes
# from its start to the given end: (end, hash, what it does).
VIDEO_ROUTINES = {
    0x42A970: (0x42AA11, "3c84c10bfe66158e", "pick a clip: speaker (race 0-6, 7 Skirineen, 8 Oolan), situation, variant (-1 = random in the range); returns the clip record or 0"),
    0x42AA11: (0x42AAA3, "e3f503975f1daf25", "least-played diplomacy clip of a situation for the sender's race"),
    0x42AAA3: (0x42AB60, "fe593ead68b0f0a5", "idle clip name for a speaker (Oolan: 1 in 10 a LOOP clip unless the tutorial)"),
    0x42AD8B: (0x42AEFC, "dacd79d7dc99f122", "show a received diplomacy clip as a pop-up with its transcript"),
    0x42AEFC: (0x42AFF0, "9c5a8fd3a7e717d2", "send a custom diplomacy message: pick its clip"),
    0x42B445: (0x42B526, "9ab15b684ba3cd1c", "black market visit: open the market, then 1 in 3 the farewell pop-up"),
    0x42B532: (0x42B599, "403f7916a69be664", "turn-1 greeting pop-up"),
    0x42B5D8: (0x42B830, "98862d436bd5a09f", "Show Video dialog procedure (10510)"),
    0x43561D: (0x4356EB, "7a500658d6fbedef", "open the research dialog (command), then 1 in 3 the keep-studying pop-up"),
    0x4359AC: (0x435A36, "f44f7c89513467f0", "open the black market (command), then 1 in 3 the farewell pop-up"),
    0x435A8B: (0x435B07, "da417997a507ace7", "open Oolan's advice (command), then 1 in 3 the NEXIT pop-up"),
    0x4364C0: (0x4366E5, "0ee1e5a1770008f9", "Current Events: show one message and its clip"),
    0x436D06: (0x436E83, "bec3827725b8e552", "game-end messages 92-94: movie, else a still"),
    0x43B4D7: (0x43B6F0, "48b7eaccdd6a423c", "Advice topic display: the topic's clip"),
    0x43CB4E: (0x43CC73, "d060e0b22fe18cdf", "intro movies"),
    0x45374C: (0x4537DB, "f36b1a590e65bf98", "copy the movie palette range into the game palette and realize it"),
    0x4537DB: (0x4539A6, "f5dba3ef980221fd", "decode and draw one frame (caption, frame box, changed rectangles)"),
    0x4539A6: (0x453AAB, "202bdd6b1c172b00", "frame step: draw, next frame, and at the last frame repeat, idle clip or close"),
    0x453AAB: (0x453B1B, "fe4c579807ddaa56", "advance a video window: up to 6 frame steps while the movie is due"),
    0x453B46: (0x453B84, "5882fdf17b73e18e", "video window WM_DESTROY"),
    0x453C2E: (0x453CBC, "bcd695344e01dde2", "video window procedure (class XenoVideo)"),
    0x453CBC: (0x453D2E, "454708bd482ceb10", "play a new movie in the open pop-up window"),
    0x453D2E: (0x454013, "dba19cbf74f796d3", "open a movie in a video window: file, size, scale, place, surface, first frame"),
    0x454013: (0x4540FE, "edca0a22333af860", "pop-up movie window"),
    0x4540FE: (0x45417A, "670c8cb4f22ca051", "movie in a dialog control"),
    0x45417A: (0x4541C4, "623780eff2657186", "close the pop-up window and the advisor box"),
    0x4541C4: (0x454219, "57473a28b1d02f6d", "close a window's movie (SmackClose)"),
    0x454219: (0x454234, "f5da22d70ce40ffb", "is a pop-up movie open"),
    0x454234: (0x45424F, "0ea1b6bf003ca2a3", "is an advisor box movie open"),
    0x45424F: (0x454266, "d9f4ccc03b4ec148", "set the movie palette range (first, count)"),
    0x454266: (0x4542A7, "eacda96ce8e78d20", "advance the advisor box, else the pop-up"),
    0x4542A7: (0x4542EC, "1b2bcaff4ef660c2", "close the advisor box"),
    0x4542EC: (0x4543DC, "c7e2b1d7d455fbc5", "advisor box window (148 x 148) and its movie"),
    0x454402: (0x454473, "5a86aaa35f207302", "modal pop-up clip: name + '.SMK', play until it ends, a key or a click"),
    0x454473: (0x45458F, "5984a617813e16d2", "victory or defeat movie"),
    0x45458F: (0x454694, "0f021279843f1dbd", "load SMACKW32.DLL"),
    0x4546AD: (0x454851, "2b2d24a28921d7fb", "advisor still or race still"),
    0x454851: (0x454944, "d965832162f33b75", "advisor box in a dialog: transcript, clip or still"),
    0x45AC91: (0x45AF0F, "913bdaf1fc518cda", "research dialog init"),
    0x45DEC3: (0x45DF90, "174f60f4262caa55", "black market dialog init"),
}

PICK = 0x42A970
# Every call of the clip picker: call -> (routine, speaker, situation, variant, bytes of the pushes, condition, shown by)
CLIP_PICKS = {
    0x4271DE: ("0x427181 hired-unit landing-site dialog init", 7, 9, -1, "6aff6a096a07", "1 in 5", "0x4271f2"),
    0x427243: ("0x427211 hired-unit landing-site dialog commands", 7, 10, -1, "6aff6a0a6a07", "the site is confirmed, 1 in 5", "0x427257"),
    0x427804: ("0x42777d Skirineen technology dialog (10250) init", 7, 7, -1, "6aff6a076a07", "always", "0x427813"),
    0x42795D: ("0x427824 Skirineen technology dialog (10250) commands", 7, 7, -1, "6aff6a076a07", "after the technology's help page (id 10)", "0x42796c"),
    0x427988: ("0x427824 Skirineen technology dialog (10250) commands", 7, 7, -1, "6aff6a076a07", "after the Skirineen help page (id 9)", "0x427997"),
    0x42ACBE: ("0x42abf6 custom diplomacy message dialog", "the sender's race (record +8)", 39, -1, "6aff6a27ff7608", "always", "0x42acc8"),
    0x42AF42: ("0x42aefc send a custom diplomacy message", "the sender's race", 39, -1, "6aff6a276945082f0100000fbe04450ed54e0050", "always", "the clip goes into the message record"),
    0x42B4A8: ("0x42b445 black market visit", 7, 6, -1, "6aff6a066a07", "after the market closes, 1 in 3, unless 0x478538", "0x42b4db"),
    0x42B553: ("0x42b532 turn-1 greeting", "the local race", 3, -1, "6aff6a03a178fa47000fbe400250", "turn 1 (0x4ed500 = 1)", "0x42b586"),
    0x435692: ("0x43561d research dialog opened by the player", "the local race", 15, -1, "6aff6a0fa178fa47000fbe400250", "after the dialog closes, 1 in 3, unless 0x478538", "0x4356c5"),
    0x4359F9: ("0x4359ac black market opened by the player", 7, 6, -1, "6aff6a066a07", "after the market closes, 1 in 3, unless 0x478538", "0x435a2c"),
    0x435ACA: ("0x435a8b Advice opened from the menu", 8, 3, -1, "6aff6a036a08", "after the Advice screen closes, 1 in 3, unless 0x478538", "0x435afd"),
    0x43657E: ("0x4364c0 Current Events message", "the local race", "the message's situation (29)", "the eliminated colony's race", "5056a178fa47000fbe400250", "situation 29", "0x436675"),
    0x4365C9: ("0x4364c0 Current Events message", "the local race", "the message's situation (10)", 0, "6a0056a178fa47000fbe400250", "situation 10, the local colony has more City Centers than any other", "0x436675"),
    0x4365E3: ("0x4364c0 Current Events message", "the local race", "the message's situation (10)", 1, "6a0156a178fa47000fbe400250", "situation 10, level with the highest other", "0x436675"),
    0x4365FE: ("0x4364c0 Current Events message", "the local race", "the message's situation (10)", 3, "6a0356a178fa47000fbe400250", "never: reached only when the situation is 54 (0x4365ec), but the situation is 10 here", "0x436675"),
    0x436614: ("0x4364c0 Current Events message", "the local race", "the message's situation (10)", 2, "6a0256a178fa47000fbe400250", "situation 10, behind the highest other", "0x436675"),
    0x43662A: ("0x4364c0 Current Events message", "the local race", "the message's situation", -1, "6aff56a178fa47000fbe400250", "any other situation", "0x436675"),
    0x43665E: ("0x4364c0 Current Events message", "the local race", 0, -1, "6aff6a00a178fa47000fbe400250", "no clip yet in this dialog and the first entry (0x47a860 is always 0)", "0x436675"),
    0x436921: ("0x4366e5 Current Events procedure", "the local race", 0, -1, "6aff6a00a178fa47000fbe400250", "after the Advice button's help page (id 9)", "0x436936"),
    0x4369F2: ("0x43694d advisor question dialog init (10200)", "record +0", "record +4", -1, "6affff7604ff36", "always", "0x436a01"),
    0x436BE4: ("0x436b07 messages 46 and 47 handler", "the local race", 0, -1, "6aff6a00a178fa47000fbe400250", "after the research dialog closes", "0x436bfb"),
    0x436C65: ("0x436c04 message 60 handler", "the local race", 0, -1, "6aff6a00a178fa47000fbe400250", "after the research dialog closes", "0x436c7c"),
    0x436CE6: ("0x436c85 message 65 handler", "the local race", 0, -1, "6aff6a00a178fa47000fbe400250", "after the research dialog closes", "0x436cfd"),
    0x436E0F: ("0x436d06 game-end message 94", "the local race", 33, -1, "6aff6a21a178fa47000fbe400250", "the victory movie did not play", "its transcript on the still 0x43ca91"),
    0x43B6B0: ("0x43b4d7 Advice topic display", 8, 2, -1, "6aff6a026a08", "the topic's clip is 1353 (0x549, the first NOPEN clip)", "0x43b6be"),
    0x4544AB: ("0x454473 victory or defeat movie", "the local race", 34, -1, "6aff6a22a178fa47000fbe400250", "messages 92 and 93", "0x454562"),
    0x4544C2: ("0x454473 victory or defeat movie", "the local race", 33, -1, "6aff6a21a178fa47000fbe400250", "message 94", "0x454562"),
    0x45AD76: ("0x45ac91 research dialog init", "the local race", "the dialog's lParam: 13 or 17", -1, "6affff750ca178fa47000fbe400250", "not in the tutorial (0x45acfa)", "0x45ad94"),
    0x45B011: ("0x45af0f research dialog commands", "the local race", 0, -1, "6aff6a00a178fa47000fbe400250", "after the Advice button's help page", "0x45b02f"),
    0x45B071: ("0x45af0f research dialog commands", "the local race", 14, -1, "6aff6a0ea178fa47000fbe400250", "the selection changes, 1 in 10, not in the tutorial", "0x45b086"),
    0x45DDCB: ("0x45dd65 black market commands", 7, 0, -1, "6aff6a006a07", "after the 13900 dialog closes (id 10)", "0x45dde6"),
    0x45DE01: ("0x45dd65 black market commands", 7, 0, -1, "6aff6a006a07", "after the 12700 dialog closes (id 13)", "0x45de1c"),
    0x45DE37: ("0x45dd65 black market commands", 7, 0, -1, "6aff6a006a07", "after the 0x45dc91 dialog closes", "0x45de4e"),
    0x45DE66: ("0x45dd65 black market commands", 7, 0, -1, "6aff6a006a07", "after the 0x45dcb2 dialog closes", "0x45de7d"),
    0x45DE99: ("0x45dd65 black market commands", 7, 3, -1, "6aff6a036a07", "after the Advice help page (0x43b9d9 9)", "0x45deb0"),
    0x45DEE8: ("0x45dec3 black market init", 7, 3, -1, "6aff6a036a07", "the market opens by itself (lParam not 0)", "0x45deff"),
    0x45DF0C: ("0x45dec3 black market init", 7, 7, -1, "6aff6a076a07", "the player opens the market (lParam 0)", "0x45df23"),
}

# Every call of a routine that plays a movie: player -> {call: (routine, arguments, bytes of the pushes, what plays and when)}
VIDEO_CALLS = {
    0x454851: {
        0x4271F2: ("0x427181", "dialog 0x57f638, speaker 7, clip", "536a07ff3538f65700", "Skirineen 9 in the hired-unit landing-site box"),
        0x427257: ("0x427211", "dialog 0x57f638, speaker 7, clip", "536a07ff3538f65700", "Skirineen 10 when the site is confirmed"),
        0x427813: ("0x42777d", "dialog, speaker 7, clip", "566a0753", "Skirineen 7 when the Skirineen technology dialog (10250) opens"),
        0x42796C: ("0x427824", "dialog, speaker 7, clip", "536a0756", "Skirineen 7 after a help page"),
        0x427997: ("0x427824", "dialog, speaker 7, clip", "536a0756", "Skirineen 7 after a help page"),
        0x42ACC8: ("0x42abf6", "dialog, the sender's race, clip", "50ff760853", "custom diplomacy message (39)"),
        0x436675: ("0x4364c0", "Events dialog, the local race, clip", "53a178fa47000fbe40025057", "the message's clip in Current Events"),
        0x436936: ("0x4366e5", "Events dialog, the local race, clip", "50a178fa47000fbe40025053", "situation 0 after the Advice button"),
        0x436A01: ("0x43694d", "dialog, record speaker, clip", "57ff3653", "the advisor question (surrender prompts, Opponent Surrenders)"),
        0x436BFB: ("0x436b07", "Events dialog, the local race, clip", "50a178fa47000fbe400250ff750c", "situation 0 after the research dialog"),
        0x436C7C: ("0x436c04", "Events dialog, the local race, clip", "50a178fa47000fbe400250ff750c", "situation 0 after the research dialog"),
        0x436CFD: ("0x436c85", "Events dialog, the local race, clip", "50a178fa47000fbe400250ff750c", "situation 0 after the research dialog"),
        0x43B6BE: ("0x43b4d7", "help window, speaker 8, clip", "506a08ff37", "Oolan 2 (NOPEN)"),
        0x43B6D7: ("0x43b4d7", "help window, speaker 8, clip record of the topic", "506a08ff37", "the topic's own clip (record +6)"),
        0x44D32D: ("0x44d2cf", "tutorial box, speaker 8, clip of the tutorial record", "506a0853", "the tutorial step's clip"),
        0x44D438: ("0x44d2cf", "tutorial box, speaker 8, the same clip", "506a0853", "Repeat (id 10)"),
        0x45AD94: ("0x45ac91", "research dialog, the local race, clip", "50a178fa47000fbe40025053", "13 or 17 when the research dialog opens"),
        0x45B02F: ("0x45af0f", "research dialog, the local race, clip", "50a178fa47000fbe40025056", "situation 0 after Advice"),
        0x45B086: ("0x45af0f", "research dialog, the local race, clip", "50a178fa47000fbe40025056", "14, 1 in 10 when the selection changes"),
        0x45DDE6: ("0x45dd65", "market dialog, speaker 7, clip 0x57f640", "ff3540f657006a0753", "Skirineen 0 after a purchase dialog"),
        0x45DE1C: ("0x45dd65", "market dialog, speaker 7, clip 0x57f640", "ff3540f657006a0753", "Skirineen 0 after a purchase dialog"),
        0x45DE4E: ("0x45dd65", "market dialog, speaker 7, clip 0x57f640", "ff3540f657006a0753", "Skirineen 0 after a purchase dialog"),
        0x45DE7D: ("0x45dd65", "market dialog, speaker 7, clip 0x57f640", "ff3540f657006a0753", "Skirineen 0 after a purchase dialog"),
        0x45DEB0: ("0x45dd65", "market dialog, speaker 7, clip 0x57f640", "ff3540f657006a0753", "Skirineen 3 after Advice"),
        0x45DEFF: ("0x45dec3", "market dialog, speaker 7, clip 0x57f640", "ff3540f657006a0753", "Skirineen 3 when the market opens by itself"),
        0x45DF23: ("0x45dec3", "market dialog, speaker 7, clip 0x57f640", "ff3540f657006a0753", "Skirineen 7 when the player opens the market"),
    },
    0x454402: {
        0x42B4DB: ("0x42b445", "clip name, 1, transcript", "506a01ff7302", "Skirineen 6 farewell after a market visit"),
        0x42B586: ("0x42b532", "clip name, 1, transcript", "506a01ff7302", "turn-1 greeting (3)"),
        0x42B743: ("0x42b5d8", "clip name d[0x4a7726 + 8 i], 1, transcript", "506a01ff34dd26774a00", "Show Video: the chosen clip"),
        0x4356C5: ("0x43561d", "clip name, 1, transcript", "506a01ff7302", "research keep-studying (15)"),
        0x435A2C: ("0x4359ac", "clip name, 1, transcript", "506a01ff7302", "Skirineen 6 farewell"),
        0x435AFD: ("0x435a8b", "clip name, 1, transcript", "506a01ff7302", "Oolan 3 (NEXIT)"),
        0x43CBBC: ("0x43cb4e", "MISC\\INTRO1L or H, 0, no caption", "6a006a008d45f050", "first intro movie"),
        0x43CC1B: ("0x43cb4e", "MISC\\INTRO2L or H, 0, no caption", "6a006a008d45e050", "second intro movie"),
        0x454562: ("0x454473", "clip name + H or L, 0, transcript", "506a008d45c050", "victory or defeat movie"),
    },
    0x454013: {
        0x42AE32: ("0x42ad8b", "name.SMK, x 0, 1, close 1, transcript", "506a016a016a008d458050", "received diplomacy clip, top right, not modal; skipped when 0x478538"),
        0x454434: ("0x454402", "name.SMK, x -1, a2, close 1, caption", "ff75106a01ff750c6aff8d45c050", "the modal pop-up"),
        0x45C79A: ("0x45c6c7", "race movie d[0x4af2b0 + 4 race], x 0, 1, close 0, no caption", "6a006a006a016a006905e4f557002f0100000fbe04450ed54e00ff3485b0f24a00", "Select Your Landing Site: the picking player's race movie, top right, stays on its last frame"),
    },
    0x4540FE: {
        0x457BD3: ("0x457b5c", "MISC\\START.SMK, control 7, dialog, 0", "6a0753e894de0000506808f04a00", "Approaching Gallius IV (9850), not in the tutorial"),
        0x45B9A2: ("0x45b95f", "race movie d[0x4af1b4 + 4 race], control 17, dialog, 0", "6a005653a1b0f14a00ff3485b4f14a00", "Select Your Race, not in the tutorial; repeats until closed (0x4a75cc = -1)"),
    },
    0x4542EC: {0x454925: ("0x454851", "dialog, x, y, speaker, name.SMK", "50ff750c575653", "the advisor box; 0 -> the still 0x4546ad")},
    0x453CBC: {0x45405B: ("0x454013", "name, a3, close flag, caption", "ff75185357ff7508", "a pop-up while the pop-up window is open: the same window")},
    0x453D2E: {
        0x453A7C: ("0x4539a6", "advisor window, 0, idle clip path, no caption", "6a008d8500ffffff506a0056", "the next idle clip in the same window"),
        0x453D23: ("0x453cbc", "pop-up window, popup, name, caption", "ff7514ff7508ff750cff35fc754a00", "pop-up in the open window"),
        0x4540F2: ("0x454013", "new pop-up window, a3, name, caption", "ff7518ff750857ff35fc754a00", "pop-up in a new window"),
        0x45416C: ("0x4540fe", "the dialog's control, a4 (0), name, no caption", "6a00ff7508ff7514ff35fc754a00", "movie in a dialog control"),
        0x4543CE: ("0x4542ec", "advisor window, 0, name, no caption", "6a00ff75186a00ff35f8754a00", "advisor box clip"),
    },
    0x454473: {
        0x436D55: ("0x436d06", "the message number", "ffb3b81d5700", "never runs: the branch is for messages 90 and 91 (0x436d29-0x436d3a), whose handler is 0x436aa8, not this routine; 92 and 93 go to 0x436d8f; fails -> a still with no text"),
        0x436D8F: ("0x436d06", "the message number (92 or 93)", "ffb3b81d5700", "defeat movie; fails -> the defeat speech on a still"),
        0x436DF8: ("0x436d06", "the message number (94)", "ffb3b81d5700", "victory movie; fails -> the transcript on a still"),
        0x442AE3: ("surrender accepted (0x4428e1)", "92", "6a5c", "defeat movie after accepting surrender"),
    },
}

# Cells the video code reads or writes: cell -> (name, value in the file, [holders], what it does). The holders are
# every relocated dword that holds the cell's address; the script stops on another.
VIDEO_CELLS = {
    0x47FACC: ("Video Playback On", 1, [0x4301AF, 0x43CDB0, 0x43CF1B, 0x44D0CE, 0x453CC3, 0x453D7E, 0x454021, 0x454107, 0x454333, 0x45D425, 0x45D5D9],
               "0: no movie opens (0x453d2e, 0x454013, 0x4540fe, 0x453cbc); the advisor box shows the still; the tutorial sets it to 1 (0x44d0ce)"),
    0x48005C: ("main window minimized", 0, [0x44456D, 0x453ABF, 0x453CCC, 0x453D87, 0x45402A, 0x454110, 0x45433C],
               "1: no movie opens and no frame step runs (0x453aab)"),
    0x47FAE0: ("Use Large Cinematics", 0, [0x43CB8C, 0x43CDE0, 0x43CF48, 0x454502, 0x45D475, 0x45D621],
               "1: the intro and the victory or defeat movies take the H file, else L"),
    0x47FAE8: ("Video Subtitles On", 0, [0x43CDF0, 0x43CF5A, 0x45384D, 0x45D443, 0x45D5F1], "1: a movie's caption is drawn (0x4537db)"),
    0x47FADC: ("Use Enlarged Talking Heads on Hi-Res displays", 1, [0x43CDD8, 0x453EB5, 0x45D457, 0x45D609],
               "1: a movie narrower than 150 px, not in the advisor box, on a screen wider than 1000 px, is drawn at scale 2 (0x453e92)"),
    0x478538: ("pop-up clips off", 0, [0x42AE1A, 0x42B489, 0x43566B, 0x4359DA, 0x435AAB, 0x454912],
               "not 0: no pop-up clip after the market, research or Advice, no diplomacy clip, and the advisor box shows the still; nothing writes it, so it is always 0"),
    0x4A75F8: ("advisor box window", -1, [0x453877, 0x453A23, 0x453B6F, 0x453B77, 0x453E88, 0x453EA8, 0x4541DF, 0x454236, 0x45423F, 0x45426B, 0x454274, 0x45427D, 0x4542AC, 0x4542B5, 0x4542BE, 0x454305, 0x45430E, 0x45431F, 0x454349, 0x454352, 0x45438E, 0x454394, 0x4543A7, 0x4543CA], "0 or -1: none"),
    0x4A75FC: ("pop-up or dialog movie window", -1, [0x453B5B, 0x453B63, 0x453CD9, 0x453CE5, 0x453CEE, 0x453CF7, 0x453D02, 0x453D1F, 0x454043, 0x45404C, 0x4540C0, 0x4540C6, 0x4540D9, 0x4540EE, 0x45411D, 0x454126, 0x45412F, 0x454137, 0x454144, 0x454153, 0x454168, 0x45417F, 0x454188, 0x454191, 0x4541D7, 0x45421B, 0x454224, 0x45428A, 0x454293, 0x45429C, 0x4543E1, 0x4543EA, 0x4543F7], "0 or -1: none"),
    0x4A75CC: ("repeat count", 0, [0x43874F, 0x4539FE, 0x453A07, 0x453A10, 0x453CDF, 0x453D08, 0x45420F, 0x457BDF, 0x45B9AD, 0x45D6C1],
               "at the last frame: not 0 -> play again (counted down unless -1); -1 only for the Select Your Race movie (0x45b9ab), every other writer stores 0"),
    0x57E994: ("close at the end", None, [0x453A87, 0x453A95, 0x453D10, 0x454067, 0x45415A, 0x454208],
               "1: at the last frame of a pop-up the pop-up and the advisor box close (0x45417a); 0: the movie stays on its last frame"),
    0x47FA8C: ("pop-up waiting", 0, [0x43CB05, 0x43CB2F, 0x43CB43, 0x43CC5E, 0x4411FD, 0x44121E, 0x45441E, 0x454454],
               "set by 0x454402 before the pop-up opens; while set, a key press (WM_KEYDOWN) or a left click in the message pump closes the pop-up and the advisor box (0x45417a) and clears it"),
    0x4A7604: ("movie scale", 1, [0x453713, 0x453724, 0x45392E, 0x45393B, 0x453948, 0x453955, 0x453BDB, 0x453BE8, 0x453DEA, 0x453E37, 0x453EBE, 0x453EC5, 0x453ECE],
               "1, or 2 for an enlarged talking head (0x453ebd)"),
    0x4A7610: ("advisor box speaker", None, [0x453A2B, 0x4543BD], "stored by 0x4542ec, read by the idle step 0x4539a6"),
    0x57E99C: ("advisor box dialog", None, [0x454317, 0x4543B5], "the dialog that owns the advisor box; another dialog gets the still while it is open"),
    0x4A7614: ("victory or defeat movie playing", 0, [0x454481, 0x454575, 0x454580], "written by 0x454473 only; nothing reads it"),
    0x4A75F4: ("opening a movie", 0, [0x453D74, 0x454001], "written by 0x453d2e only; nothing reads it"),
    0x4A75C4: ("voice chat paused for video", 1, [0x453D5A], "1 in the file; 0x453d2e stores 1 again when Mpsound voice chat runs; nothing reads it"),
}

DISPATCH_BYTES = [
    # (address, bytes, why)
    (0x4365EC, "83fe36", "cmp esi,0x36: the situation (10 here), not the message number, is compared with 54"),
    (0x453EB3, "833ddcfa470000", "cmp d[0x47fadc],0 in the scale block"),
    (0x43564C, "6a0d", "research dialog lParam 13 (0x43561d)"),
    (0x436B9E, "6a11", "research dialog lParam 17 (0x436b07)"),
    (0x436C3D, "6a11", "research dialog lParam 17 (0x436c04)"),
    (0x436CBE, "6a11", "research dialog lParam 17 (0x436c85)"),
    (0x427665, "6a11", "research dialog lParam 17 (Skirineen technology purchase)"),
    (0x45ACFA, "833d209c490000", "cmp d[0x499c20],0: tutorial -> the still in the research dialog"),
    (0x454500, "833de0fa470000", "cmp d[0x47fae0],0: H or L"),
]
MESSAGE_TABLE = 0x47A8A0      # 18-byte records: +2 handler, +6 message number


def check_video(exe):
    import hashlib
    from computer_players import calls_of
    for a, (end, want, _) in VIDEO_ROUTINES.items():
        got = hashlib.sha256(exe.read(a, end - a)).hexdigest()[:16]
        if got != want:
            raise SystemExit("routine %s: hash %s, expected %s" % (h(a), got, want))
    for a, hx, why in DISPATCH_BYTES:
        need_bytes(exe, a, hx, why)
    for m in range(90, 95):
        r = MESSAGE_TABLE + 18 * m
        if struct.unpack("<h", exe.read(r + 6, 2))[0] != m:
            raise SystemExit("message table record %d" % m)
        want = 0x436AA8 if m < 92 else 0x436D06
        if u32(exe, r + 2) != want:
            raise SystemExit("message %d handler %s" % (m, h(u32(exe, r + 2))))

    def calls(target, listed):
        found = set(calls_of(exe, target))
        if found != set(listed):
            raise SystemExit("calls of %s: %s, listed %s" % (h(target), sorted(map(h, found)), sorted(map(h, listed))))
        held = holders_in(exe, target, target + 1)
        if held:
            raise SystemExit("%s is held by %s" % (h(target), [h(x) for x in held]))

    picks = []
    calls(PICK, CLIP_PICKS)
    for c, (rt, spk, sit, var, before, cond, shown) in sorted(CLIP_PICKS.items()):
        b = bytes.fromhex(before)
        if exe.read(c - len(b), len(b)) != b:
            raise SystemExit("pick %s: bytes before it %s" % (h(c), exe.read(c - len(b), len(b)).hex()))
        picks.append([h(c), rt, spk, sit, var, cond, shown])
    out = {}
    for t, cl in VIDEO_CALLS.items():
        calls(t, cl)
        rows = []
        for c, (rt, args, before, what) in sorted(cl.items()):
            b = bytes.fromhex(before)
            if exe.read(c - len(b), len(b)) != b:
                raise SystemExit("call %s: bytes before it %s" % (h(c), exe.read(c - len(b), len(b)).hex()))
            rows.append([h(c), rt, args, what])
        out[h(t)] = rows
    cells = []
    for a, (name, val, holders, what) in VIDEO_CELLS.items():
        found = holders_in(exe, a, a + 4)
        if holders is not None and found != sorted(holders):
            raise SystemExit("cell %s: holders %s" % (h(a), [h(x) for x in found]))
        try:
            fv = struct.unpack("<i", exe.read(a, 4))[0]
        except ValueError:
            fv = "uninitialised (0 at start)"
        if val is not None and fv != val:
            raise SystemExit("cell %s: %d in the file, listed %d" % (h(a), fv, val))
        cells.append([h(a), name, fv, len(found), what])
    return picks, out, cells

# How movies are opened, scaled, placed, stepped, repeated and closed (sessions 53, 102 and 103). Every number is read
# from its instruction (imm checks the opcode bytes first); need_bytes checks the instructions a sentence rests on.
SMACK_NAMES = 0x4A7638       # '%s.SMK', then the SMACKW32.DLL names that 0x45458f passes to GetProcAddress
SMACK_PROCS = [(0x4545EC, 0x61, 0x4A75D0), (0x4545FC, 0x6F, 0x4A75D4), (0x45460C, 0x82, 0x4A75D8), (0x45461F, 0x92, 0x4A75DC),
               (0x454632, 0x9D, 0x4A75E0), (0x454645, 0xAC, 0x4A75E4), (0x454658, 0xB7, 0x4A75E8),
               (0x45467D, 0xC3, 0x4A75EC)]
ADVANCE_CALLERS = {     # every call of 0x454266 (advance the advisor box, else the pop-up): routine -> when it runs
    0x439737: "the world build (9850 progress steps)", 0x43E0B1: "a world picture step", 0x43E296: "a world picture step",
    0x43E5B1: "the rivers step of the world picture", 0x43EA14: "the shading step of the world picture",
    0x442C7A: "nothing (no caller)", 0x444445: "WM_TIMER of the main window, every 66 ms tick (first thing it does)",
    0x454402: "the modal pop-up's loop, once per pump pass", 0x457B5C: "the 9850 Approaching Gallius IV init, after START.SMK opens",
}


def video_rules(exe):
    from computer_players import calls_of
    smack = []
    for at, off, cell in SMACK_PROCS:
        need_bytes(exe, at, "8d4" + "6%02x" % off if off < 0x80 else "8d86" + struct.pack("<I", off).hex(), "SMACKW32 name offset")
        need_bytes(exe, at + (3 if off < 0x80 else 6) + 8, "a3" + struct.pack("<I", cell).hex(), "GetProcAddress result cell")
        smack.append([h(cell), exe.cstr(SMACK_NAMES + off).lstrip("_")])
    need_bytes(exe, 0x45466B, "833d8c1c4d0001", "SmackSoundUseMSS loaded when the platform id 0x4d1c8c is 1 ...")
    need_bytes(exe, 0x454674, "833d8c1c4d0000", "... or 0")
    need_bytes(exe, 0x44E56C, "833dec754a000074", "SmackSoundUseMSS called when loaded ...")
    need_bytes(exe, 0x44E575, "ff37ff15ec754a00", "... with the sound driver")
    need_bytes(exe, 0x453A85, "833d94e9570000", "last frame: close at the end tested ...")
    need_bytes(exe, 0x453A8E, "e8e7060000c70594e9570001000000", "... 0x45417a, then the cell set to 1 again")
    callers = {}
    for c in calls_of(exe, 0x454266):
        r = routine_of(exe, c)
        if r not in ADVANCE_CALLERS:
            raise SystemExit("0x454266 called from %s in %s, not listed" % (h(c), h(r)))
        callers.setdefault(h(r), []).append(h(c))
    if set(int(k, 16) for k in callers) != set(ADVANCE_CALLERS):
        raise SystemExit("a listed caller of 0x454266 no longer calls it")
    small = imm(exe, 0x453E7A, "81ff")
    if (imm(exe, 0x453E9E, "81ff"), imm(exe, 0x453E92, "813decd84d00")) != (small, 1000):
        raise SystemExit("scale block constants")
    big = imm(exe, 0x453EAE, "b8")
    need_bytes(exe, 0x453EB3, "833ddcfa470000750148", "scale 2 only with Use Enlarged Talking Heads, else 1")
    need_bytes(exe, 0x453DE8, "c70504764a0001000000", "scale 1 before the caption is wrapped")
    right = imm(exe, 0x453EEB, "83c0", 1, signed=True)
    top = imm(exe, 0x453EF4, "83c2", 1)
    wide, wide_add = imm(exe, 0x453EF7, "81ff"), imm(exe, 0x453EFF, "83c0", 1)
    need_bytes(exe, 0x453F0E, "3bf97511", "corner move skipped when the width already fits ...")
    need_bytes(exe, 0x453F1E, "3b4df87413", "... and the height too")
    need_bytes(exe, 0x453ED5, "83bd68ffffff00750683", "corner move needs the window's left not 0 or popup")
    need_bytes(exe, 0x453F36, "83bd68ffffff00753783", "centred when the window's left is 0 and popup is 0")
    wrap = -imm(exe, 0x453E31, "8d47", 1, signed=True)
    cap = imm(exe, 0x453E0E, "68")
    path_len = imm(exe, 0x453D9F, "6a", 1)
    flags = imm(exe, 0x453DB0, "b8")
    need_bytes(exe, 0x453DC2, "6aff", "SmackOpen extra buffer -1")
    need_bytes(exe, 0x454071, "33c089c68bd833ff", "x == -1: x, y and popup are 0")
    pop_x = imm(exe, 0x454081, "81c3", 4, signed=True)
    pop_y = imm(exe, 0x45408D, "83c6", 1)
    need_bytes(exe, 0x4540A3, "6a0a6a0a", "pop-up window made 10 x 10")
    pop_id = imm(exe, 0x454098, "68")
    box_id = imm(exe, 0x454361, "68")
    box_w, box_h = imm(exe, 0x45436C, "68"), imm(exe, 0x454367, "68")
    frame_box = imm(exe, 0x45386C, "817b04")
    steps = imm(exe, 0x453AF7, "83fe", 1)
    need_bytes(exe, 0x4539DE, "8b430c483b83700300007612", "last frame: frame +0x370 >= frames +0xc - 1")
    need_bytes(exe, 0x453A05, "833dcc754a00ff7406ff0dcc754a00", "repeat count counted down unless -1")
    need_bytes(exe, 0x453A67, "80bd00ffffff00", "idle clip opened unless its path is empty")
    need_bytes(exe, 0x454204, "0033c0a394e9570033c0a3cc754a00", "closing a movie clears 0x57e994 and 0x4a75cc")
    need_bytes(exe, 0x453FEE, "56e8", "a failed open destroys the window")
    need_bytes(exe, 0x453D8E, "33c0e975020000", "refused before SmackOpen: 0 without DestroyWindow")
    need_bytes(exe, 0x454331, "833dccfa470000750d833d5c00480000", "advisor box: goes on when Video Playback is on or the window is minimized")
    need_bytes(exe, 0x441204, "817de0000100007409817de001020000", "pump: WM_KEYDOWN or WM_LBUTTONDOWN closes")
    need_bytes(exe, 0x441216, "e85f2f0100", "pump close calls 0x45417a")
    need_bytes(exe, 0x43CB03, "c7058cfa470001000000", "still screen sets 0x47fa8c")
    need_bytes(exe, 0x43CB40, "33c0a38cfa4700", "still screen clears 0x47fa8c at its end")
    need_bytes(exe, 0x43CC5B, "33c0a38cfa4700", "intro clears 0x47fa8c at its end")
    full = (imm(exe, 0x43CB5E, "6a", 1), imm(exe, 0x43CB59, "68"))
    if full != (imm(exe, 0x45454E, "6a", 1), imm(exe, 0x454549, "68")):
        raise SystemExit("the intro and the victory movie set different palette ranges")
    back = (imm(exe, 0x43CC64, "6a", 1), imm(exe, 0x43CC62, "6a", 1))
    if back != (imm(exe, 0x45456B, "6a", 1), imm(exe, 0x454569, "6a", 1)):
        raise SystemExit("the intro and the victory movie restore different palette ranges")
    name_buf = -imm(exe, 0x454410, "8d45", 1, signed=True)
    text_len = imm(exe, 0x45452D, "68")
    suffix = {"H": exe.cstr(0x4A7688), "L": exe.cstr(0x4A768A)}
    if suffix != {"H": "H", "L": "L"} or exe.cstr(SMACK_NAMES) != "%s.SMK":
        raise SystemExit("name suffixes")
    loop_n = imm(exe, 0x42AB03, "b9")
    ctl = imm(exe, 0x454877, "6a", 1)
    tr_len = imm(exe, 0x4548BC, "68")
    head = imm(exe, 0x4548A6, "8db0", 4, signed=True)
    y_add = imm(exe, 0x4548B9, "83c7", 1)
    tr_dy, tr_w, tr_dh = imm(exe, 0x4548FA, "8d87"), imm(exe, 0x4548F5, "68"), imm(exe, 0x4548EF, "05", 4, signed=True)
    return {
        "smacker_functions": {"loader": "0x45458f loads SMACKW32.DLL (name 0x4a768c, handle 0x57e998) once; each cell holds the address GetProcAddress returns for the name at 0x4a7638 + offset",
                              "cells": smack, "sound": "0x4a75ec SmackSoundUseMSS is loaded only when the platform id 0x4d1c8c is 0 or 1 (always: 0x4303e4 stores 1) and called once, at 0x44e577, with the Miles sound driver after the sound start-up"},
        "players": [
            ["0x453d2e", "open(window, popup, name, caption)", "opens a movie in a video window; every other player ends in it"],
            ["0x454013", "pop-up(name, x, popup, close, caption)", "a pop-up movie window (class XenoVideo, id %d) or the open one" % pop_id],
            ["0x454402", "modal pop-up(name, popup, caption)", "name + '.SMK', a pop-up at x -1 with close 1, then the pump runs until it ends, a key or a click"],
            ["0x4540fe", "dialog movie(name, control, -, popup)", "a movie in a dialog's control; the control becomes the pop-up window (0x4a75fc)"],
            ["0x4542ec", "advisor box(dialog, x, y, speaker, name, -)", "a %d x %d video window (id %d) in a dialog" % (box_w, box_h, box_id)],
            ["0x454851", "advisor box in a dialog(dialog, speaker, clip record)", "the transcript, then the clip by 0x4542ec, else the still 0x4546ad"],
            ["0x454473", "victory or defeat movie(message)", "92, 93 situation 34, 94 situation 33 for the local race"],
            ["0x43cb4e", "intro", "MISC\\INTRO1 and MISC\\INTRO2 (L or H), then the copyright still"],
        ],
        "open": {
            "routine": "0x453d2e",
            "network_voice": "when MPLAYER (0x4b4cac) and 0x4a04a8 are set: 0x4a75c4 = 1, calls d[0x4b4cd8], then waits until d[0x4b4cc4]() is not 0",
            "refused": "returns 0, the window kept, when Video Playback On (0x47facc) is 0 or the main window is minimized (0x48005c)",
            "path": "0x440878(name, buffer, %d): the name as it is when _lopen opens it, else the CD path 0x4dd938 + name when 0x47fa94; the name is copied either way" % path_len,
            "smackopen": "SmackOpen(path, 0x%x, -1) (0x200 is never added: edi is 0)" % flags,
            "missing_file": "SmackOpen returns 0: DestroyWindow(window), returns 0",
            "window_longs": "0 the Smacker handle, 4 the caption (0x57e890) or 0, 8 the bitmap, 0xc the surface slot",
            "caption": "copied up to %d characters to 0x57e890 and wrapped in font 0 at the movie width - %d (the scale is 1 at that point)" % (cap, wrap),
            "surface": "0x421070(window, h << 16 | w) after scaling; fails: DestroyWindow(window), returns 0",
            "first_frame": "SmackToBuffer(smack, 0, 0, w, h, the slot's bits 0x4dcd84, 1 when the slot's +8 0x4dcd8c is below 0 else 0) when the window has a slot; 0x4a7600 = 1; palette 0x45374c; 0x4a75f4 = 0; returns 1",
        },
        "scale": {
            "cell": "0x4a7604", "default": 1, "enlarged": big,
            "rule": "%d when (popup or (w < %d and the window is not the advisor box)) and the screen width 0x4dd8ec > 1000 and w < %d and the window is not the advisor box and Use Enlarged Talking Heads (0x47fadc) is set; otherwise 1" % (big, small, small),
            "applies": "w and h are multiplied by the scale; the frame blit 0x47fca0 and the caption place divide by it",
        },
        "place": {
            "centred": "when the window's left (in main-window client coordinates) is 0 and popup is 0: ((0x4dd8ec - w) / 2, (0x4dd8f0 - h) / 2), w and h scaled",
            "corner": "when popup, or w < %d and not the advisor box, and the window's left is not 0 or popup: x = 0x4dd8ec - w - %d (+%d when the scaled w > %d), y = bar height 0x577f8c + %d; SetWindowPos only when the scaled size differs from the window's size, so a window of the right size keeps its place" % (small, -right, wide_add, wide, top),
            "else": "popup 0 and (w >= %d or the advisor box) with the window's left not 0: not moved, scale 1" % small,
            "new_pop_up": "0x454013 makes the window 10 x 10: at x -1 at (0, 0) with popup 0 (0x454077 clears it), so a modal pop-up from 0x454402 that gets a new window is centred (in the open pop-up window, 0x453cbc, its popup argument is passed on); at any other x at (0x4dd8ec - %d, bar height + %d) with the given popup" % (-pop_x, pop_y),
            "wm_move": "0x453b1b: a window whose x is not a multiple of 4 is moved to (x + 1) & ~3",
        },
        "frame_step": {
            "routine": "0x4539a6(window, smack)",
            "palette": "0x45374c when 0x4a7600 (set by open and WM_ACTIVATE) or smack +0x68 (palette changed)",
            "draw": "0x4537db: SmackDoFrame (0x4a75d0) not 0 -> nothing drawn, returns 1; no surface slot 1-9 -> 0; caption 0x4536db when Video Subtitles On (0x47fae8) and window long 4; a framed box (0x43a1b8 three times) when the movie width < %d and not the advisor box; then each SmackToBufferRect (0x4a75d4) rectangle blitted by 0x47fca0 at the scale" % frame_box,
            "next": "frame (smack +0x370) < frames (smack +0xc) - 1: SmackNextFrame, returns 1",
            "last_frame": "repeat count 0x4a75cc not 0: counted down unless -1, SmackNextFrame (back to frame 0), returns 0; else the advisor box: its next idle clip in the same window; else close at the end 0x57e994 set: 0x45417a closes the pop-up window and the advisor box, then 0x57e994 = 1 again (0x453a93; the close set it to 0): harmless, since every opener of a pop-up or dialog movie writes it (0x453cbc, 0x454013, 0x4540fe) and an advisor box movie takes the idle branch first; else nothing: the movie stays on its last frame",
            "advance": "0x453aab(window): skipped for window 0 or -1, when minimized (0x48005c) or re-entered (0x4a75f0); up to %d frame steps while SmackWait (0x4a75e4) returns 0, stopping when a step returns 0" % steps,
            "advance_order": "0x454266 advances the advisor box when it is open, else the pop-up window: one window per call",
            "advance_callers": [[r, ADVANCE_CALLERS[int(r, 16)], c] for r, c in sorted(callers.items())],
        },
        "repeat": {
            "cell": "0x4a75cc",
            "writers": "-1 only by 0x45b9ab after the Select Your Race movie opens (it repeats until the dialog closes); 0 by 0x43874e, 0x457bde (START.SMK), 0x45d6c0 and 0x45420e (every close of a movie, 0x4541c4); 0x453cbc keeps it across a new movie in the open pop-up window",
        },
        "idle": {
            "routine": "0x42aaa3(speaker)",
            "rule": "speaker -1: the local race's idle range (situation 0); 7: Skirineen situation 0; 8: 1 in %d (random number mod %d == 0) the LOOP range (Oolan situation 1) unless the tutorial (0x499c20), else Oolan situation 0; a race: its situation 0; then a random clip of the range (second draw, mod the range size)" % (loop_n, loop_n),
            "when": "at the last frame of an advisor box movie (0x4539a6) with the repeat count 0: name + '.SMK', the path by 0x440878 into a 255-byte buffer, the old movie closed (0x4541c4), opened again with popup 0 and no caption",
            "speaker": "0x4a7610, stored by 0x4542ec",
            "missing_file": "SmackOpen fails, so open destroys the advisor box window (WM_DESTROY 0x453b46 sets 0x4a75f8 = -1): the box goes empty and no still is shown",
        },
        "close": {
            "close_at_end": "0x57e994: set from the close argument by 0x454013 (and by 0x453cbc); 0 by 0x4540fe and by every close (0x4541c4)",
            "close_routine": "0x45417a: DestroyWindow(pop-up window 0x4a75fc), the main window redrawn, then 0x4542a7 closes the advisor box",
            "close_movie": "0x4541c4(window): for the pop-up or advisor window only: SmackClose (0x4a75e8), window long 0 = 0, 0x57e994 = 0, 0x4a75cc = 0",
            "key_or_click": "while 0x47fa8c is set, a WM_KEYDOWN or WM_LBUTTONDOWN in the message pump (0x4411fb) calls 0x45417a and clears 0x47fa8c; the message still goes on to its window",
            "pop_up_waiting": "0x47fa8c is set by 0x454402 before its pop-up opens and by the still screen 0x43ca91; the pop-up loop runs the pump while it is set, the pop-up window is open (0x454219) and the game is not quitting (0x4dd91c)",
            "left_set": "when the pop-up does not open (Video Playback off, minimized, a missing file, another advisor box movie open) 0x454402 returns 0 with 0x47fa8c still 1: the next key press or left click anywhere closes whatever pop-up or advisor box movie is showing then; the next still screen (0x43ca91) or the end of the intro clears it",
        },
        "names": {
            "smk": "0x454402 and the idle step add '%%s.SMK' (0x4a7638); the modal pop-up's buffer is %d bytes" % name_buf,
            "large": "the intro (0x43cb8c) and the victory or defeat movie (0x454500) add H (0x4a7688) when Use Large Cinematics (0x47fae0) is set, else L (0x4a768a)",
            "victory_text": "LoadString(the clip's transcript, %d bytes) is the caption" % text_len,
        },
        "palette_range": {
            "routine": "0x45424f(first, count): the entries a movie's palette is copied into (0x4a7608, 0x4a760c)",
            "movies": [back[0], back[1]], "intro_and_game_end": [full[0], full[1]],
            "rule": "the intro and the victory or defeat movie set entries %d-%d before playing and %d-%d after" % (full[0], full[0] + full[1] - 1, back[0], back[0] + back[1] - 1),
        },
        "advisor_box": {
            "place": "0x454851: control %d's rectangle; x = left + (width - %d) / 2, y = top + %d; transcript LoadString(clip +6, %d) into control 5, moved to (x, y + %d, %d, control height - %d)" % (ctl, -head, y_add, tr_len, tr_dy, tr_w, -tr_dh),
            "refused": "0x4542ec returns 0 (the still shows) when a pop-up movie is open (0x454219), when the box is open for another dialog (0x57e99c), or when Video Playback is off and the window is not minimized; with Video Playback off and the window minimized it makes the window and open refuses, so the box stays empty and the still shows as well",
            "same_dialog": "the box's movie is closed (0x4541c4) and the window reused at its old place",
            "still": "0x4546ad(dialog, x, y, speaker, 0) when 0x4542ec returns 0 or 0x478538 is set (never: nothing writes it)",
        },
        "game_end": {
            "routine": "0x454473(message)",
            "steps": "0x4a7614 = 1 (never read); the advisor box closed (0x4542a7); 92 and 93 pick situation 34, 94 situation 33, for the local race; the speed bar and background windows destroyed (0x442622) and the message log cleared (0x4371aa); no clip -> returns; name + H or L, transcript as caption, palette %d-%d, modal pop-up with popup 0, palette %d-%d again" % (full[0], full[0] + full[1] - 1, back[0], back[0] + back[1] - 1),
        },
        "settings": "Video Playback On 0x47facc, Use Large Cinematics 0x47fae0, Video Subtitles On 0x47fae8, Use Enlarged Talking Heads 0x47fadc (Personal Settings 0x45d425-0x45d621, DEADLOCK.PRF 0x43cdb0-0x43cf5a); see video_cells",
        "unread_cells": "0x4a7614 (0x454473), 0x4a75f4 (0x453d2e) and 0x4a75c4 (0x453d2e, 1 in the file) are written and never read",
    }


# ---------------------------------------------------------------- video against the documents (step 4c, session 103)
CODE_END = 0x465C00          # the code section ends here; a higher address is data
# Code addresses the video paragraphs name that are no pick, player call or video routine: address -> (test, why).
# Tests: no_caller (no call and no relocated holder), routine (a routine starts there), holds:X (its routine holds
# address X in a relocated dword), call_in:R (a call of it lies in routine R), inside:R (it lies in routine R),
# push:A:HEX (bytes HEX at A, in its routine).
DOC_PLACED = {
    0x42AB60: ("no_caller", "head-clip picker (situation 1)"),
    0x42ABAB: ("no_caller", "tail-clip picker (situation 2)"),
    0x4275ED: ("push:0x427665:6a11", "Skirineen technology purchase: the research dialog with lParam 17"),
    0x442929: ("holds:0x43694d", "surrender prompt: advisor question dialog 10200, whose init picks by its record"),
    0x435C8F: ("holds:0x43694d", "Surrender command: advisor question dialog 10200"),
    0x441D98: ("holds:0x43694d", "Opponent Surrenders: advisor question dialog 10200"),
    0x439737: ("holds:0x457b5c", "world build: opens 9850, whose init plays START.SMK"),
    0x438742: ("holds:0x457b5c", "load: CreateDialogParamA of 9850"),
    0x438579: ("holds:0x457b5c", "the load routine"),
    0x43B9D9: ("holds:0x43b971", "opens Deadlock Help 10300, whose topic display 0x43b4d7 plays the topic's clip"),
    0x43CA91: ("routine", "still screen (sets and clears 0x47fa8c)"),
    0x4411FB: ("inside:0x4411b8", "the message pump's close test"),
    0x415727: ("routine", "a computer player's choice of diplomacy message type"),
    0x44455B: ("holds:0x48005c", "main window WM_SIZE: sets the minimized flag"),
    0x44E806: ("inside:0x44e7fa", "sound tick: game sound paused while an advisor box is open"),
    0x453707: ("inside:0x4536db", "caption draw: the text's place"),
    0x45372F: ("inside:0x4536db", "caption draw: the draw call"),
    0x4536DB: ("call_in:0x4537db", "draws the caption over a frame"),
    0x453B1B: ("call_in:0x453c2e", "video window WM_MOVE"),
    0x453B84: ("call_in:0x453c2e", "video window WM_PAINT"),
    0x421115: ("call_in:0x453b46", "frees the video window's off-screen picture"),
    0x421070: ("routine", "makes the video window's off-screen picture"),
    0x4210A8: ("inside:0x421070", "frees the old picture first"),
    0x42110B: ("inside:0x421070", "the end without a new picture, which leaves the window longs as they were"),
    0x439BAC: ("call_in:0x45374c", "realizes the palette after a movie palette copy"),
    0x43A1B8: ("call_in:0x4537db", "box fill: the frame round a small movie"),
    0x442622: ("call_in:0x454473", "destroys the toolbar and background windows"),
    0x4371AA: ("call_in:0x454473", "clears the message log"),
    0x44E577: ("push:0x44e577:ff15ec754a00", "the one call of SmackSoundUseMSS"),
}
EVENT_ODDS = [   # 0x4364c0: the first clip of a Current Events dialog 3 in 5, later ones 1 in 5 (spec .247584)
    (0x436518, "833dd01e4d00007509", "no clip yet in this dialog (0x4d1ed0 = 0): draw ..."),
    (0x436526, "a8017416", "... an even number plays at once, else ..."),
    (0x43652F, "b90500000033d2f7f185d20f85f1000000", "... the draw mod 5 must be 0, as for every later message"),
    (0x436540, "c705d01e4d0001000000", "a clip shown: 0x4d1ed0 = 1"),
]
U114 = (99068, 101069)        # UI U11.4 table rows
VIDEO_SPEC = ["276379", "277347", "278074", "278820", "247584"]
VIDEO_UI = ["96064", "101433", "101182", "160143", "277285"]


def check_video_docs(exe, data, spec, ui, d, need, same, n):
    from computer_players import calls_of
    T = data["tables"]
    picks, players, rules = T["clip_picks"]["calls"], T["video_calls"]["players"], T["video_rules"]
    known = {}
    for c in picks:
        known.setdefault(int(c[1].split()[0], 16), "pick routine")
        known[int(c[0], 16)] = "pick"
        if c[6].startswith("0x"):
            known[int(c[6], 16)] = "pick shown by"
    for p, rows in players.items():
        known[int(p, 16)] = "player"
        for r in rows:
            known[int(r[0], 16)] = "player call"
            if r[1].startswith("0x"):
                known.setdefault(int(r[1].split()[0], 16), "player caller")
    for r in rules["routines"]:
        known[int(r[0], 16)] = "video routine"
    for r in rules["frame_step"]["advance_callers"]:
        known.setdefault(int(r[0], 16), "advances a movie (0x454266)")
    tables = {int(T[k]["address"], 16) for k in ("video_clips", "race_movies", "race_movies_2", "cd_check_movies")}
    tables |= {int(T["clip_ranges"][k]["address"], 16) for k in ("races", "skirineen", "oolan")}
    cells = {int(c[0], 16) for c in T["video_cells"]["cells"]}

    def rt(a):
        return a if exe.read(a, 3) == b"\x55\x8b\xec" else routine_of(exe, a)

    def place(a):
        if a in known:
            return known[a]
        if a >= CODE_END:
            if a in tables or a in cells:
                return "table or cell"
            held = {rt(x) for x in holders_in(exe, a, a + 4) if x < CODE_END}
            return "held by %s" % h(min(held & set(known))) if held & set(known) else None
        if a in DOC_PLACED:
            test, _ = DOC_PLACED[a]
            if test == "no_caller":
                ok = not calls_of(exe, a) and not holders_in(exe, a, a + 1)
            elif test == "routine":
                ok = exe.read(a, 3) == b"\x55\x8b\xec"
            elif test.startswith("holds:"):
                x = int(test[6:], 16)
                ok = any(rt(y) == rt(a) for y in holders_in(exe, x, x + 1))
            elif test.startswith("call_in:"):
                ok = any(routine_of(exe, c) == int(test[8:], 16) for c in calls_of(exe, a))
            elif test.startswith("inside:"):
                ok = routine_of(exe, a) == int(test[7:], 16)
            else:
                _, at, hx = test.split(":")
                ok = rt(int(at, 16)) == rt(a) and exe.read(int(at, 16), len(hx) // 2).hex() == hx
            return "hand-placed" if ok else None
        r = rt(a)
        return "inside %s" % h(r) if r in known else None

    def addresses(where, text):
        for a in re.findall(r"0x[0-9a-f]{6}\b", text or ""):
            n[0] += 1
            if place(int(a, 16)) is None:
                d(where, "%s is no pick, player call, video routine, table or cell, and not in DOC_PLACED" % a)

    def para_any(text, pid):
        return para(text, pid)

    # 1. every address the video paragraphs give is placed
    sit_rows = re.findall(r"^\[\.(\d+)\] \| (\d+) \| [^|]+ \| [^|]+ \| [\d/]+ \| (.*) \|$",
                          spec.split("{table .110005}")[1].split("\n#")[0], re.M)
    for pid, s, trig in sit_rows:
        addresses("spec .%s" % pid, trig)
    for pid in VIDEO_SPEC:
        addresses("spec .%s" % pid, para(spec, pid))
    for pid in VIDEO_UI:
        addresses("UI .%s" % pid, para(ui, pid))
    u114 = [(pid, t) for pid, t in re.findall(r"^\[mghqw6rscwp\.(\d+)\] (\|.*)$", ui, re.M) if U114[0] <= int(pid) <= U114[1]]
    same("UI U11.4", len(u114) > 0, True, "table rows found")
    for pid, t in u114:
        addresses("UI .%s" % pid, t)

    # 2. every pick is named in the spec and in the UI doc: its call, routine, shown-by call or an address inside it
    def aliases(c):
        r = int(c[1].split()[0], 16)
        out = {int(c[0], 16), r}
        if c[6].startswith("0x"):
            out.add(int(c[6], 16))
        return out, r

    def named(text, c):
        al, r = aliases(c)
        for a in re.findall(r"0x[0-9a-f]{6}\b", text):
            a = int(a, 16)
            if a in al or (a < CODE_END and rt(a) == r):
                return True
            if a in DOC_PLACED and DOC_PLACED[a][0] == "holds:" + h(r):
                return True
        return False
    spec_v = " ".join([t for _, _, t in sit_rows] + [para(spec, p) or "" for p in VIDEO_SPEC])
    ui_v = " ".join([t for _, t in u114] + [para(ui, p) or "" for p in VIDEO_UI])
    for c in picks:
        same("spec .110006 and video paragraphs", named(spec_v, c), True, "pick %s (%s) named" % (c[0], c[1]))
        same("UI U11.4 and video paragraphs", named(ui_v, c), True, "pick %s (%s) named" % (c[0], c[1]))

    # 3. race situations: a row that says never played has no pick and no message; the others have one
    msg_sit = {struct.unpack("<h", exe.read(0x47A8A0 + 18 * m + 0xC, 2))[0] for m in range(1, 98)}
    fixed = set()
    for c in picks:
        if isinstance(c[2], int) and c[2] in (7, 8):
            continue
        if isinstance(c[3], int):
            fixed.add(c[3])
        elif not c[3].startswith("record"):
            fixed |= {int(x) for x in re.findall(r"\d+", c[3])}
    # situations that come from elsewhere: the least-played diplomacy picker and the advisor question dialog's records
    picker = lambda a: a == 0x42AA11 or DOC_PLACED.get(a, ("",))[0] == "holds:0x43694d"
    for pid, s, trig in sit_rows:
        s = int(s)
        played = s in fixed or s in msg_sit or any(picker(int(a, 16)) for a in re.findall(r"0x[0-9a-f]{6}", trig))
        same("spec .%s" % pid, not trig.startswith("never played"), played, "situation %d played" % s)

    # 4. Skirineen (.278074) and Oolan (.278820) situations
    p = para(spec, "278074")
    sk = {}
    for c in picks:
        if c[2] == 7:
            sk.setdefault(c[3], []).append(c)
    m = need("spec .278074", p, r"Situations ([\d, and]+) are never played", "Skirineen situations never played")
    if m:
        same("spec .278074", sorted(int(x) for x in re.findall(r"\d+", m.group(1))),
             sorted(set(range(len(T["clip_ranges"]["skirineen"]["values"]))) - set(sk)), "Skirineen situations never played")
    if p:
        seg = {}
        for part in re.split(r"; ", p.split(". Situations ")[0]):
            mm = re.search(r"(?:^|Situation )(\d+) (?:plays |when|after|one time)", part)
            if mm:
                seg[int(mm.group(1))] = part
        for s, cs in sorted(sk.items()):
            for c in cs:
                same("spec .278074", named(seg.get(s, ""), c), True, "Skirineen %d pick %s named in its clause" % (s, c[0]))
    p = para(spec, "278820")
    oo = {c[3] for c in picks if c[2] == 8}
    same("spec .278820", sorted(oo), [2, 3], "Oolan situations picked by call")
    m = need("spec .278820", p, r"1 \(NLOOP\) one idle loop in (\d+)", "Oolan LOOP")
    if m:
        same("spec .278820", int(m.group(1)), int(re.search(r"8: 1 in (\d+)", rules["idle"]["rule"]).group(1)), "LOOP odds")
    need("spec .278820", p, r"4 and 5 \(head and tail\) are never played", "Oolan 4 and 5")
    same("spec .278820", 4 in oo or 5 in oo, False, "Oolan 4 and 5 picked")

    # 5. Current Events odds (.247584)
    for a, hx, why in EVENT_ODDS:
        n[0] += 1
        if exe.read(a, len(hx) // 2).hex() != hx:
            d("spec .247584", "bytes at %s: %s (%s)" % (h(a), exe.read(a, len(hx) // 2).hex(), why))
    need("spec .247584", para(spec, "247584"), r"3 times in 5 for the first video of each opening of the dialog, then 1 time in 5 \(0x4364c0, flag 0x4d1ed0\)", "odds")

    # 6. how advisor clips play (.276379)
    p = para(spec, "276379")
    box = re.search(r"a (\d+) x (\d+) video window", " ".join(x[2] for x in rules["players"]))
    need("spec .276379", p, r"plays the clip in a %s×%s window" % box.groups(), "advisor box size")
    m = need("spec .276379", p, r"for Oolan one loop in (\d+) plays a LOOP clip", "LOOP odds")
    if m:
        same("spec .276379", m.group(1), re.search(r"8: 1 in (\d+)", rules["idle"]["rule"]).group(1), "LOOP odds")
    pops = []
    for r in players["0x454402"]:
        c = [x for x in picks if x[6] == r[0] and r[1] != "0x454473"]
        if c:
            pops.append(("Skirineen %d" % c[0][3]) if c[0][2] == 7 else ("Oolan %d" % c[0][3]) if c[0][2] == 8 else "%d" % c[0][3])
    same("spec .276379", sorted(set(pops)), ["15", "3", "Oolan 3", "Skirineen 6"], "pop-up clips by pick")
    need("spec .276379", p, r"the turn-1 greeting \(3\), research keep-studying \(15\), the black market farewell \(Skirineen 6\) and Oolan's farewell \(Oolan 3\)\.", "pop-up list")
    small = re.search(r"\(w < (\d+) and", rules["scale"]["rule"]).group(1)
    need("spec .276379", p, r"Such a pop-up gets a new window centered on the screen \(0x454013 passes popup 0 for x −1\), drawn at twice its size when it is narrower than %s px, the screen is wider than 1000 px and Use Enlarged Talking Heads is on" % small, "pop-up place and scale")
    same("spec .276379", rules["scale"]["enlarged"], 2, "twice its size")
    same("spec .276379", "x == -1" in rules["place"]["new_pop_up"] or "at x -1 at (0, 0) with popup 0" in rules["place"]["new_pop_up"], True, "popup 0 for x -1")
    need("spec .276379", p, r"until the clip ends, a key is pressed or the left mouse button is clicked \(0x4411fb; the key or click still acts as usual\)", "wait")
    same("spec .276379", "WM_KEYDOWN or WM_LBUTTONDOWN" in rules["close"]["key_or_click"] and "still goes on" in rules["close"]["key_or_click"], True, "key or click")
    need("spec .276379", p, r"the wait flag 0x47fa8c stays set, so the next key press or left click closes whatever pop-up or advisor box movie is showing then, until a still screen \(0x43ca91\) or the end of the intro clears the flag", "flag left set")
    same("spec .276379", "0x43ca91" in rules["close"]["left_set"] and "still 1" in rules["close"]["left_set"], True, "flag left set")
    need("spec .276379", p, r"If the idle clip the advisor box turns to has no file, the box's window is destroyed and stays empty, with no still \(0x4539a6, 0x453d2e\)", "missing idle file")
    same("spec .276379", "no still" in rules["idle"]["missing_file"], True, "missing idle file")
    need("spec .276379", p, r"In the tutorial the research dialog's box shows the still \(0x45acfa\) and situation 14 is not played", "tutorial research")
    same("spec .276379", [c[5] for c in picks if c[3] == 14], ["the selection changes, 1 in 10, not in the tutorial"], "situation 14 condition")

    # 7. clip names without a file (.122380)
    m = need("spec .122380", para(spec, "122380"), r"Show Video can choose each of the (\d+) entries without a file; for those its pop-up does not open \(0x454402 returns 0\)", "Show Video and missing files")
    if m:
        same("spec .122380", int(m.group(1)), len(MISSING_CLIP_FILES), "entries without a file")
    same("spec .122380", [r[0] for r in players["0x454402"] if r[1] == "0x42b5d8"], ["0x42b743"], "Show Video plays through 0x454402")

    # 8. UI U11.1: the routines that test Video Playback On and the minimized flag
    for pid, cell, skip in (("96064", 0x47FACC, set()), ("101433", 0x48005C, {0x4542EC})):
        row = para(ui, pid)
        want = sorted({rt(x) for x in holders_in(exe, cell, cell + 4)} & {int(r[0], 16) for r in rules["routines"]} - skip)
        got = sorted(x for x in (int(a, 16) for a in re.findall(r"0x[0-9a-f]{6}", (row or "").split("|")[3])) if x < CODE_END)
        same("UI .%s" % pid, [h(x) for x in got], [h(x) for x in want], "movie routines that test %s" % h(cell))
    need("UI .96064", para(ui, "96064"), r"do not play; nor do the pop-up clips, the intro and the victory or defeat movie", "pop-ups refused too")

    # 9. UI .101182 and .160143
    p = para(ui, "101182")
    need("UI .101182", p, r"no movie starts \(0x453cbc, 0x453d2e, 0x454013, 0x4540fe\)", "minimized refusals")
    m = need("UI .101182", p, r"up to (\d+) characters, wrapped at spaces to the movie width less (\d+) px", "caption")
    if m:
        same("UI .101182", [int(m.group(1)), int(m.group(2))], [int(x) for x in re.search(r"up to (\d+) characters .* width - (\d+)", rules["open"]["caption"]).groups()], "caption length and wrap")
    trans = sorted(r[1] for r in players["0x454402"] if "transcript" not in r[2])
    same("UI .101182", trans, ["0x43cb4e", "0x43cb4e"], "0x454402 callers without a transcript")
    need("UI .101182", p, r"whose every caller but the intro passes the clip's transcript \(turn-1 greeting, research keep-studying, Skirineen farewell, Oolan's NEXIT, Show Video in 10510, the victory and defeat movies\)", "caption callers")
    p = para(ui, "160143")
    m = need("UI .160143", p, r"A movie narrower than (\d+) px that is not the advisor box gets a frame", "frame box")
    if m:
        same("UI .160143", m.group(1), re.search(r"width < (\d+)", rules["frame_step"]["draw"]).group(1), "frame box width")
    need("UI .160143", p, r"2 for a movie narrower than %s px that is not the advisor box on a screen wider than 1000 px while Use Enlarged Talking Heads is on" % small, "scale")
    same("UI .160143", sorted(re.findall(r"(Smack\w+) (0x4a75[0-9a-f]{2})", p or "")), sorted((nm, c) for c, nm in rules["smacker_functions"]["cells"]), "Smacker cells")
    need("UI .160143", p, r"WM_DESTROY → 0x453b46 closes the movie \(0x4541c4, only when the window is the movie window 0x4a75fc or the advisor box 0x4a75f8 at that moment, 0x4541d5-0x4541e3: SmackClose and window long 0 cleared when long 0 holds a movie, and the close flag 0x57e994 and the repeat count 0x4a75cc set to 0 even when it held none\)", "WM_DESTROY")
    same("UI .160143", "SmackClose (0x4a75e8), window long 0 = 0, 0x57e994 = 0, 0x4a75cc = 0" in rules["close"]["close_movie"], True, "close a movie")

    # 10. UI .277285, the movie paragraph of session 103
    p = para(ui, "277285")
    num = lambda k, pat: re.search(pat, rules[k[0]][k[1]]).groups()
    m = need("UI .277285", p, r"SmackOpen\(path, 0x([0-9a-f]+), −1\) fails \(file missing\) the window is destroyed", "SmackOpen")
    if m:
        same("UI .277285", m.group(1), num(("open", "smackopen"), r"0x([0-9a-f]+)")[0], "SmackOpen flags")
    need("UI .277285", p, r"Scale \(0x4a7604\): 2 when the movie is narrower than %s px, the window is not the advisor box, the screen is wider than 1000 px and Use Enlarged Talking Heads is on, else 1" % small, "scale")
    m = need("UI .277285", p, r"x = screen width − width − (\d+) \(\+(\d+) when the scaled width is over (\d+)\), y = toolbar height \(0x577f8c\) \+ (\d+), but only when its size changes", "corner")
    if m:
        same("UI .277285", m.groups(), num(("place", "corner"), r"- w - (\d+) \(\+(\d+) when the scaled w > (\d+)\), y = bar height 0x577f8c \+ (\d+)"), "corner place")
    m = need("UI .277285", p, r"made (\d+) × (\d+): for x −1 at \(0, 0\) with popup 0.*?otherwise at \(screen width − (\d+), toolbar height \+ (\d+)\)", "new pop-up")
    if m:
        same("UI .277285", (m.group(1), m.group(2)), ("10", "10"), "pop-up window size")
        same("UI .277285", m.groups()[2:], num(("place", "new_pop_up"), r"\(0x4dd8ec - (\d+), bar height \+ (\d+)\)"), "pop-up window place")
    closes = {r[1]: r[2] for r in players["0x454013"]}
    same("UI .277285", ("close 1" in closes["0x42ad8b"], "close 1" in closes["0x454402"], "close 0" in closes["0x45c6c7"]), (True, True, True), "close flags of the pop-ups")
    need("UI .277285", p, r"\(pop-ups made with close 1: the modal clip pop-ups and the diplomacy clip\).*\(dialog movies, the landing-site race movie\)", "close flags")
    adv = {a: w for a, w, _ in rules["frame_step"]["advance_callers"]}
    world = sorted(a for a, w in adv.items() if "world" in w)
    m = need("UI .277285", p, r"the world-build and world-picture steps behind 9850 \(([0-9a-fx, ]+)\)", "world steps")
    if m:
        same("UI .277285", sorted(m.group(1).split(", ")), world, "advance callers in the world build")
    same("UI .277285", sorted(adv), sorted(world + ["0x442c7a", "0x444445", "0x454402", "0x457b5c"]), "advance callers")
    need("UI .277285", p, r"from the main window's 66 ms timer \(0x444445\), each pass of the modal pop-up's loop, .* and 9850's init; each call runs up to %s frame steps" % re.search(r"up to (\d+) frame steps", rules["frame_step"]["advance"]).group(1), "advance")
    need("UI .277285", p, r"only the Select Your Race movie sets −1, 0x45b9ab", "repeat -1")
    same("UI .277285", "-1 only by 0x45b9ab" in rules["repeat"]["writers"], True, "repeat -1")
    unread = sorted(c[0] for c in T["video_cells"]["cells"] if "nothing reads it" in c[4])
    m = need("UI .277285", p, r"(0x[0-9a-f]+), (0x[0-9a-f]+) and (0x[0-9a-f]+) are written by the movie code but never read", "unread cells")
    if m:
        same("UI .277285", sorted(m.groups()), unread, "cells never read")
    need("UI .277285", p, r"destroys the toolbar and background windows \(0x442622\) and clears the message log \(0x4371aa\)", "game end")
    need("UI .277285", p, r"SmackSoundUseMSS is always loaded \(platform id 1\) and called once, with the sound driver \(0x44e577\)", "SmackSoundUseMSS")


NOT_NAMED = ["WAV\\CONSTR_6.WAV"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--exe", default=DEF_EXE)
    ap.add_argument("--game", default=None)
    ap.add_argument("--data", default=os.path.normpath(os.path.join(HERE, "..", "data")))
    ap.add_argument("--out", default=None)
    ap.add_argument("--spec", default=os.path.join(TOOLS, "spec.txt"))
    ap.add_argument("--ui", default=os.path.join(TOOLS, "ui.txt"))
    ap.add_argument("--audio", default=DEF_AUDIO)
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    exe = Exe(a.exe)
    data = build(exe, a.data)
    out = a.out or os.path.join(a.data, "audio_video.json")
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(dumps(data) + "\n")
    T = data["tables"]
    print("wrote %s: %d sounds, %d tracks, %d ambience lists, %d sound cells, %d clips, %d race movies, %d CD check movies" % (
        out, len(T["sound_files"]["values"]), len(T["music_files"]["values"]), len(T["ambience_lists"]["lists"]),
        len(T["sound_cells"]["cells"]), len(T["video_clips"]["values"]), 2 * len(T["race_movies"]["values"]),
        len(T["cd_check_movies"]["values"])))
    print("video: %d clip picks, %d calls in %d players, %d cells, %d routines" % (
        len(T["clip_picks"]["calls"]), sum(len(v) for v in T["video_calls"]["players"].values()), len(T["video_calls"]["players"]),
        len(T["video_cells"]["cells"]), len(T["video_rules"]["routines"])))
    if a.check:
        game = a.game or os.path.dirname(os.path.abspath(a.exe))
        return check(exe, data, a.spec, a.ui, a.audio, game, a.data)
    return 0


if __name__ == "__main__":
    sys.exit(main())
