# 0x43c420 ArtifactsAndNativeShrinesPlacement
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43c420 |
| Name | ArtifactsAndNativeShrinesPlacement |
| Range | 0x43c420-0x43c4a4 132 sha256:327c9eefb51ccd2670c27e988c7d92de5e76ff42bb5de4644603b82b58e1f0f3 |
| System | 6 |
| File | 06_buildings/0x43c420_ArtifactsAndNativeShrinesPlacement.md |
| Status | written |
| Build order | 4 |
| Tracker | 1293 |
| Rules | F10.1 |
| Arguments | cdecl; none |
| Returns | none |
| Reads | 0x47fb68:i16 territory count; 0x4f241e:territory records (0x6ce bytes each; + 0x1c u32 flags, + 0x1d bit 1 = flag 0x100 not in play, + 0x20 i8 owner, + 0x21 u8 terrain, + 0x7e u8 world-cell count, not 0 = in use); 0x4dd87c:ptr color map buffer; 0x4dd7f0:u32 Native Shrine count |
| Writes | 0x4dd7f0:u32 Native Shrine count (+ 1 per shrine placed); territory + 0x1c (u32 flags, bit 0x10 ancient artifact set) |
| Random | second generator xN @0x43c43e,0x43c47c loop |
| Calls | 0x440678 RandomBelowLimit; 0x4294c2 AutomaticBuildingPlace |
| Called by | 0x441680 NewGamePlayersAndWorldSetup |
| Data | buildings.csv |
| Tests | T3-0x43c420-01 |

## What it does

For every territory record from 0 to the territory count (both included) draws RandomBelowLimit(8); on 0, a territory that is in use, land, not flagged 0x100 and owned by no colony (and only while the color map 0x4dd87c exists) gets the ancient-artifact flag (+ 0x1c bit 0x10). Such a territory also gets a Native Shrine (0x4294c2(territory, 34)) when the shrine count is 0, else when a second draw RandomBelowLimit(10) gives 0; the count is raised after each placing call, whether it placed a shrine or not.

## How it is used

Run once by game setup 0x441680 at 0x44194e, only when Random Events (0x47fb50) is on. Draw order (second generator): per record in number order, first the 1-in-8 draw at 0x43c43e (made for every record, before any test), then, only for a record that just got its artifact while the shrine count is not 0, the 1-in-10 draw at 0x43c47c. The placing call 0x4294c2 reaches no draw routine.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi  ; 0x43c420-0x43c425
ptr label = 0x47f39c     # the text 'Place', the draw's label (never read by the draw routine) ; 0x43c426
i32 number = 0                                               ; 0x43c42b
while number <= sx16(i16[0x47fb68]) (signed)     # 0 to the territory count, both included; the code jumps to the test first ; 0x43c42d, 0x43c494-0x43c49d
    ptr territory = 0x4f241e + number * 0x6ce     # territory record; product signed, lower 32 bits kept ; 0x43c42f-0x43c435
    if RandomBelowLimit 0x440678(8, label) == 0     # 0 to 7; drawn for every record, before any test ; 0x43c43b-0x43c445
        if u8[territory + 0x7e] != 0     # in use (world-cell count) ; 0x43c447-0x43c44b
            if u32[0x4dd87c] != 0     # the color map exists        ; 0x43c44d-0x43c454
                if (u8[territory + 0x1d] & 1) == 0     # not flag 0x100 of + 0x1c (not in play) ; 0x43c456-0x43c45a
                    if u8[territory + 0x21] != 0     # land (terrain 0 is ocean) ; 0x43c45c-0x43c460
                        if sx8(i8[territory + 0x20]) == -1     # owned by no colony ; 0x43c462-0x43c467
                            u32[territory + 0x1c] = u32[territory + 0x1c] | 0x10     # ancient artifact ; 0x43c469
                            if u32[0x4dd7f0] == 0 or RandomBelowLimit 0x440678(10, label + 6) == 0     # first shrine always; later 1 in 10 (label 'Place2'); drawn only when the count is not 0 ; 0x43c46d-0x43c483
                                call 0x4294c2(territory, 34)     # place a finished Native Shrine (building 34) ; 0x43c485-0x43c488
                                u32[0x4dd7f0] = u32[0x4dd7f0] + 1     # shrine count, raised whatever 0x4294c2 did ; 0x43c48d
                            end
                        end
                    end
                end
            end
        end
    end
    number = number + 1                                      ; 0x43c493
end
frame pop edi; pop esi; pop ebx; pop ebp; ret                ; 0x43c49f-0x43c4a3
```
