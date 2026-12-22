# 0x4444d1 MouseModeCancelAndMoviesClose
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4444d1 |
| Name | MouseModeCancelAndMoviesClose |
| Range | 0x4444d1-0x4444f4 35 sha256:7c730da338dec258ba8bcd799b2771ae65d31879a6102aec7dd2ba50d78de8c2 |
| System | 13 |
| File | 13_interface/0x4444d1_MouseModeCancelAndMoviesClose.md |
| Status | written |
| Build order | 6 |
| Tracker | 1467 |
| Rules | F37.1 |
| Arguments | stdcall ret 4; pause_sound:u32@[ebp+8] (1 when the game window is switched away from, 0 for the Esc key) |
| Returns | none (eax holds what the last call left) |
| Reads | none |
| Writes | none (through its callees: the pause reason bits 0x4a04bc and 0x4a04b8 when pause_sound is not 0, the movie and advisor clip windows, the pointer picture record 0x4d1e20 and the balloon help window) |
| Random | none |
| Calls | 0x44f44a SoundPauseForReason; 0x45417a MovieAndAdvisorClipWindowsClose; 0x4542a7 AdvisorClipWindowClose; 0x4444c2 PointerPictureRemoveAndBalloonHelpClose |
| Called by | 0x4444f4 MainWindowApplicationActivationChanged; 0x444b09 MainWindowCommand |
| Data | none |
| Tests |  |

## What it does

When pause_sound is not 0 it pauses the sound for reason 2 (window inactive); then in every case it closes any pop-up or dialog movie window and the advisor clip window (0x45417a, then 0x4542a7 again, which then finds nothing to close), drops any picture on the pointer without its drop routine and closes the balloon help (0x4444c2).

## How it is used

Called with 0 by the command switch 0x444b09 for command 410, the Esc key (0x445021, F37.1 .393524: it cancels the current mouse mode, such as an armed Demolish or a carried building, unit, resource or colonists), and with 1 by 0x4444f4 when the main window gets WM_ACTIVATEAPP with wParam 0, that is when the player switches to another program (UI .155303).

## Pseudocode

```
frame push ebp; mov ebp, esp                                 ; 0x4444d1-0x4444d2
u32 pause_sound = argument 1     # 1 when the game window is switched away from (0x4444f4), 0 for the Esc key (command 410) ; 0x4444d4
if pause_sound != 0                                          ; 0x4444d4-0x4444d8
    SoundPauseForReason 0x44f44a(2)     # reason 2: window inactive ; 0x4444da-0x4444dc
end
MovieAndAdvisorClipWindowsClose 0x45417a()     # any pop-up or dialog movie window, then the advisor clip window ; 0x4444e1
AdvisorClipWindowClose 0x4542a7()     # the advisor clip window again; already closed by 0x45417a, so this does nothing more ; 0x4444e6
PointerPictureRemoveAndBalloonHelpClose 0x4444c2()     # the picture on the pointer is dropped without its drop routine; the balloon help closes ; 0x4444eb
frame pop ebp; ret 4                                         ; 0x4444f0-0x4444f1
```
