# 0x452815 SoundEffectBattleCries
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x452815 |
| Name | SoundEffectBattleCries |
| Range | 0x452815-0x45287b 102 sha256:93fbfae58ee74a072484ffc393cf0522b855d7813b4c2e245b948e49f7a8f1b6 |
| System | 15 |
| File | 15_sound_video/0x452815_SoundEffectBattleCries.md |
| Status | written |
| Build order | 4 |
| Tracker | 1825 |
| Rules | Assets: audio |
| Arguments | stdcall ret 4; battle:ptr@[ebp+8] (battle record being replayed, 0x4d03c4 + 0x68 x n) |
| Returns | none |
| Reads | battle+0x58:ptr first battle unit; unit+0x30:ptr next battle unit |
| Writes | none |
| Random | first generator x2 @0x452839,0x452849 |
| Calls | 0x4240f3 BerserkRaceValueOfBattleUnit; 0x440696 FirstGeneratorNext; 0x44edba SoundEffectPlayAtRandomPitch |
| Called by | 0x452e86 BattleReplayStart |
| Data | audio_video.json#tables.sound_rules; audio_video.json#tables.sound_calls; audio_video.json#tables.sound_files |
| Tests |  |

## What it does

Counts the units of the battle list for which Berserk applies (BerserkRaceValueOfBattleUnit 0x4240f3 not 0), picks one cry (a draw modulo 5, plus 5 when a second draw modulo 50 is 0) and plays sound 36 + cry (berz_a to berz_j) centered (pan 64) at random pitch once per counted unit.

## How it is used

Called once by the replay start 0x452e86 at 0x452f50, after the window layout and the combat music, so again on each Replay Battle. Draw order, all first generator: the cry draw modulo 5 (0x452839), the draw modulo 50 (0x452849), both made even when no unit is Berserk; then one pitch draw in SoundEffectPlayAtRandomPitch 0x44edba per counted unit (sounds 36 to 45 have no random variant).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x452815-0x45281a
i32 berserk_count = 0                                            ; 0x45281b
ptr battle = argument 1     # battle record being replayed       ; 0x45281d
ptr unit = u32[battle + 0x58]     # first battle unit            ; 0x452820
while unit != 0     # tested at the top before the first pass, then at the end of each pass ; 0x452823-0x452825, 0x452835-0x452837
    if BerserkRaceValueOfBattleUnit 0x4240f3(unit) != 0     # Berserk applies: infantry on the Berserk order of a race with the Berserk switch ; 0x452827-0x45282f
        berserk_count = berserk_count + 1                        ; 0x452831
    end
    unit = u32[unit + 0x30]     # next battle unit               ; 0x452832
end
# the two cry draws are made even when no unit is Berserk
u32 first_draw = FirstGeneratorNext 0x440696()     # 0 to 32,767 ; 0x452839
u32 cry = first_draw % 5     # unsigned div: the remainder is kept; 0 to 4 ; 0x45283e-0x452847
u32 second_draw = FirstGeneratorNext 0x440696()     # 0 to 32,767 ; 0x452849
if second_draw % 50 == 0, cry = cry + 5     # unsigned div: the remainder is tested; 656 of the 32,768 draws; cry 5 to 9 ; 0x45284e-0x45285b
i32 played = 0                                                   ; 0x45285e
while berserk_count > played (signed)     # tested at the top before the first pass, then at the end of each pass ; 0x452860-0x452862, 0x452870-0x452872
    SoundEffectPlayAtRandomPitch 0x44edba(cry + 0x24, 0x40)     # sound 36 + cry (berz_a to berz_j), pan 64: centered; one first-generator draw; the channel it returns is not used ; 0x452864-0x45286a
    played = played + 1                                          ; 0x45286f
end
frame pop edi; pop esi; pop ebx; pop ebp; ret 4                  ; 0x452874-0x452878
```
