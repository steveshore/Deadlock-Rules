# Formula of 0x42b445 SkirineenVisitCheckAndSchedule, from
# rewrite\pseudocode\10_missions_events\0x42b445_SkirineenVisitCheckAndSchedule.md
# FirstGeneratorNext 0x440696 runs as its own formula file. Mode 0 with the turn number at or above the
# next-visit turn reaches DialogBoxParamA (0x465ab5), a Windows function with no fake: that path is not
# runnable on its own and is not among the cases (its lines are written, but have no formula files behind
# their calls). The cases are mode 0 before the visit turn (no visit) and every other mode.
ADDRESS = 0x42b445
KEEP = 40
TURN = 0x4ed500                         # i32 turn number
NEXT_VISIT = 0x478eb4                   # i32 next-visit turn of the black market
NEVER_WRITTEN = 0x478538                # u32, always 0


def formula(m, mode):
    if mode == 0:                                                    # 0x42b44f-0x42b453
        if m.i32(TURN) < m.i32(NEXT_VISIT):                          # 0x42b459-0x42b464
            return None
        m.call(0x465ab5, m.u32(0x4dd8bc), 0x32c8, m.u32(0x4dd8c4), 0x45df90, 1, site=0x42b482)  # DialogBoxParamA
        if m.u32(NEVER_WRITTEN) == 0:                                # 0x42b487-0x42b48e
            draw = m.call(0x440696, site=0x42b490)                   # 0x42b490
            if u32(draw) % 3 == 0:                                   # 0x42b495-0x42b4a0
                clip = m.call(0x42a970, 7, 6, -1, site=0x42b4ad)     # 0x42b4a2-0x42b4ad
                if clip != 0:                                        # 0x42b4af-0x42b4b1
                    text = 0                                         # the 256-byte local buffer (path not run)
                    m.call(0x465917, m.u32(0x4dd8bc), m.i16(clip + 6), text, 0x100, site=0x42b4ca)   # LoadStringA
                    m.call(0x454402, m.u32(clip + 2), 1, text, site=0x42b4db)    # MoviePopUpClipPlayAndWait
    draw5 = m.call(0x440696, site=0x42b4e0)                          # 0x42b4e0
    gap = i32(u32(draw5) % 5 + i32(m.i32(TURN) - 2))                 # 0x42b4e5-0x42b4f8
    least_gap = 20                                                   # 0x42b4fb
    if gap <= least_gap:                                             # 0x42b502-0x42b512
        gap = least_gap
    m.set_u32(NEXT_VISIT, i32(gap + m.i32(TURN)))                    # 0x42b514-0x42b51a
    return None                                                      # 0x42b51f-0x42b523


def case(random, mode, turn, next_visit):
    return {'arguments': {'mode': mode},
            'globals': [[TURN, 'i32', turn], [NEXT_VISIT, 'i32', next_visit]],
            'first_seed': random.getrandbits(32)}


def noted(c, note):
    c['note'] = note
    return c


def cases(random, runs):
    for turn in (0, 1, 2, 17, 18, 19, 21, 22, 23, 24, 100, 0x7fffffff, -1, -0x80000000, 0x7ffffffd):
        for mode in (1, -1, 2):
            yield noted(case(random, mode, turn, random.getrandbits(16)), 'mode %d, turn %d' % (mode, turn))
    for turn, visit in ((0, 1), (19, 20), (-5, 0), (-0x80000000, 0x7fffffff), (100, 101)):
        yield noted(case(random, 0, turn, visit), 'mode 0, turn %d below the visit turn %d: no visit' % (turn, visit))
    for _ in range(runs):
        mode = random.choice([1, 1, random.getrandbits(32) | 1, 0])
        turn = random.choice([random.randrange(0, 300), i32(random.getrandbits(32))])
        if mode == 0:
            turn = min(turn, 0x7ffffc00)
            yield case(random, 0, turn, turn + random.randrange(1, 1000))
        else:
            yield case(random, mode, turn, i32(random.getrandbits(32)))
