# Formula of 0x421ac3 SpriteScriptsAndMovesStep, from
# rewrite\pseudocode\14_graphics\0x421ac3_SpriteScriptsAndMovesStep.md
# Run as the exe's own code (their formula files on the formula side): SpriteFrameSet 0x421a1d,
# SpriteScriptSwitchOnVariable 0x4216e5, SpriteChangedAreaAddRectangle 0x4218de, FirstGeneratorNext 0x440696.
# Stubbed on both sides (calls and arguments compared, answer 0):
# - SpriteFreeWithAttachedSprites 0x421841 (it needs the sprite in the game's slot area 0x4bce8c-0x4bf40c
#   and runs SpriteSlotUnlinkAndFree 0x421363 with its own callees); with the stub the end word's sprite is
#   not unlinked or cleared, so the script pointer is stored back into a sprite that keeps its other bytes;
# - SoundEffectPlayCentered 0x44eda3 and SoundEffectStopByNumber 0x44f6c5 (the sound driver).
# SpriteScriptSwitchOnVariable is given the address of the interpreter's script pointer, a stack local in the
# exe; the formula holds that local at the scratch place SCRATCH (top of the fake heap, never used by the
# exe), whose bytes are left out of the comparison (IGNORE_WRITES).
ADDRESS = 0x421ac3
KEEP = 40
STUBS = {0x421841: 0, 0x44eda3: 0, 0x44f6c5: 0}
SCRATCH = 0x203ffff0
IGNORE_WRITES = [(SCRATCH, 4)]
SPRITE_LIST_HEAD = 0x4bce88
AREA = 0x4bce78
FRAMES = 6


def variable_place(sprite, variable):
    return u32(sprite + 0x2c + sx16(variable) * 2)


def formula(m, steps):
    sprite = m.u32(SPRITE_LIST_HEAD)                                         # 0x421acc
    while sprite != 0:                                                       # 0x421ad2-0x421ad4
        next_sprite = m.u32(sprite + 0x38)                                   # 0x421ada-0x421add
        if m.u8(sprite + 0x0) & 4 != 0:                                      # 0x421ae0-0x421ae3
            sprite_freed = 0                                                 # 0x421ae9
            steps_left = i32(steps)                                          # 0x421aef-0x421af2
            while steps_left > 0 and sprite_freed == 0:                      # 0x421e43-0x421e4c
                script = m.u32(sprite + 0x34)                                # 0x421af7-0x421afa
                if script != 0:                                              # 0x421afd-0x421aff
                    m.set_u16(sprite + 0x1e, m.u16(sprite + 0x1e) - 1)       # 0x421b05
                    if m.i16(sprite + 0x1e) <= 0:                            # 0x421b09-0x421b10
                        step_ended = 0                                       # 0x421b16-0x421b1c
                        while script != 0 and step_ended == 0:               # 0x421db5-0x421dc0
                            word = m.u16(script)                             # 0x421b21-0x421b24
                            script = u32(script + 2)                         # 0x421b27
                            if word & 0x8000 == 0:                           # 0x421b2b-0x421b2e
                                m.call(0x421a1d, sprite, sx16(word), site=0x421b35)   # SpriteFrameSet
                                step_ended = 1                               # 0x421b3a-0x421b40
                                continue
                            opcode = word & 0xff                             # 0x421b45
                            if opcode > 0xb:                                 # 0x421b4a-0x421b4d
                                continue
                            if opcode == 1:                                  # 0x421b8a
                                script = m.u32(script)                       # 0x421b8d-0x421b92
                            elif opcode == 2:                                # 0x421b97
                                variable = m.i16(script)                     # 0x421b9a
                                script = u32(script + 2)                     # 0x421b9d
                                m.set_u32(SCRATCH, script)                   # the local script pointer
                                m.call(0x4216e5, SCRATCH, m.i16(variable_place(sprite, variable)),
                                       site=0x421bb3)                        # 0x421ba1-0x421bb3
                                script = m.u32(SCRATCH)
                            elif opcode == 3:                                # 0x421bb8
                                script = u32(script + 2)                     # 0x421bbb
                                variable = m.i16(u32(script - 2))            # 0x421bbf
                                target_address = script                      # 0x421bc2
                                script = u32(script + 4)                     # 0x421bc5
                                target = m.u32(target_address)               # 0x421bc9
                                place = variable_place(sprite, variable)
                                if m.u16(place) != 0:                        # 0x421bcb-0x421bd4
                                    m.set_u16(place, m.u16(place) - 1)       # 0x421bda-0x421bdd
                                    script = target                          # 0x421be2-0x421be5
                            elif opcode in (4, 5):                           # 0x421bea / 0x421c5d
                                script = u32(script + 2)
                                variable = m.i16(u32(script - 2))            # word 1
                                word_address = script
                                script = u32(script + 2)
                                lowest_frame = m.i16(word_address)           # word 2
                                word_address = script
                                script = u32(script + 2)
                                highest_frame = m.i16(word_address)          # word 3
                                word_address = script
                                script = u32(script + 4)
                                target = m.u32(word_address)
                                shown_frame = quotient(i32(m.u32(sprite + 0x16) - m.u32(sprite + 0x1a)), 16)   # 0x421c18-0x421c25
                                if shown_frame & 0xffff != m.u16(variable_place(sprite, variable)):   # 0x421c28-0x421c30
                                    if opcode == 4:
                                        if lowest_frame & 0xffff == shown_frame & 0xffff:   # 0x421c36-0x421c39
                                            new_frame = highest_frame        # 0x421c3b-0x421c3f
                                        else:
                                            new_frame = sx16(shown_frame) - 1   # 0x421c41-0x421c44
                                        site = 0x421c47
                                    else:
                                        if shown_frame & 0xffff == highest_frame & 0xffff:  # 0x421ca9-0x421cad
                                            new_frame = lowest_frame         # 0x421caf-0x421cb2
                                        else:
                                            new_frame = sx16(shown_frame) + 1   # 0x421cb4-0x421cb7
                                        site = 0x421cba
                                    m.call(0x421a1d, sprite, new_frame, site=site)   # SpriteFrameSet
                                    script = target                          # 0x421c4c / 0x421cbf
                                    step_ended = 1
                            elif opcode == 6:                                # 0x421cd0
                                script = u32(script + 2)
                                variable = m.i16(u32(script - 2))            # 0x421cd7
                                word_address = script
                                script = u32(script + 2)
                                value = m.u16(word_address)                  # 0x421ce1
                                m.set_u16(variable_place(sprite, variable), value)   # 0x421ce4-0x421cec
                            elif opcode == 7:                                # 0x421cf1
                                script = u32(script + 2)
                                variable = m.i16(u32(script - 2))            # 0x421cf8-0x421cfb
                                word_address = script
                                script = u32(script + 2)
                                lowest = m.i16(word_address)                 # 0x421d06
                                word_address = script
                                script = u32(script + 2)
                                highest = m.i16(word_address)                # 0x421d10-0x421d13
                                draw = m.call(0x440696, site=0x421d17)       # FirstGeneratorNext
                                span = u32(highest - lowest + 1)             # 0x421d1c-0x421d26
                                remainder_kept = draw % span                 # 0x421d28-0x421d2a (span 0: divide fault)
                                m.set_u16(variable_place(sprite, variable), lowest + remainder_kept)   # 0x421d2c-0x421d38
                            elif opcode == 8:                                # 0x421d3a
                                m.call(0x4218de, m.i16(sprite + 0xe), m.i16(sprite + 0x10),
                                       m.i16(sprite + 0x12), m.i16(sprite + 0x14), site=0x421d4e)
                                m.call(0x421841, sprite, site=0x421d54)      # SpriteFreeWithAttachedSprites
                                step_ended = 1                               # 0x421d59
                                sprite_freed = 1                             # 0x421d5f-0x421d65
                            elif opcode == 9:                                # 0x421d67
                                m.set_u16(sprite + 0x1e, m.u16(script))      # 0x421d6a-0x421d6d
                                script = u32(script + 2)                     # 0x421d71
                                step_ended = 1
                            elif opcode == 10:                               # 0x421d7d
                                script = u32(script + 2)
                                variable = m.i16(u32(script - 2))            # 0x421d84
                                if variable > 0:                             # 0x421d87-0x421d8a
                                    m.set_u16(sprite + 0x1e, m.u16(variable_place(sprite, variable)))   # 0x421d8c-0x421d94
                                    step_ended = 1
                            elif opcode == 11:                               # 0x421da0
                                m.call(0x44eda3, 0x12, site=0x421da2)        # SoundEffectPlayCentered
                                m.call(0x44f6c5, 0x35, site=0x421da9)        # SoundEffectStopByNumber
                                m.call(0x44f6c5, 0x36, site=0x421db0)
                            # opcode 0: nothing
                        m.set_u32(sprite + 0x34, script)                     # 0x421dc6-0x421dc9
            # the move part
                if m.i16(sprite + 0x2a) > 0:                                 # 0x421dcc-0x421dd1
                    m.set_u16(sprite + 0x2a, m.u16(sprite + 0x2a) - 1)       # 0x421dd3-0x421dd7
                elif m.u16(sprite + 0x22) != 0 or m.u16(sprite + 0x24) != 0:  # 0x421dd9-0x421de5
                    m.call(0x4218de, m.i16(sprite + 0xe), m.i16(sprite + 0x10),
                           m.i16(sprite + 0x12), m.i16(sprite + 0x14), site=0x421dfb)
                    m.set_u32(sprite + 0x6, m.i32(sprite + 0x6) + m.i16(sprite + 0x22))   # 0x421e00-0x421e04
                    m.set_u32(sprite + 0xa, m.i32(sprite + 0xa) + m.i16(sprite + 0x24))   # 0x421e07-0x421e0b
                    frame = m.u32(sprite + 0x16)                             # 0x421e0e
                    height = m.i16(u32(frame + 0x6))                         # 0x421e11-0x421e15
                    width = m.i16(u32(frame + 0x4))                          # 0x421e16-0x421e1d
                    top = i32((m.i32(sprite + 0xa) >> 8) + m.i16(u32(frame + 0x2)))   # 0x421e1e-0x421e2d
                    left = i32((m.i32(sprite + 0x6) >> 8) + m.i16(u32(frame + 0x0)))  # 0x421e2e-0x421e3c
                    m.call(0x4218de, left, top, width, height, site=0x421e3d)
                steps_left -= 1                                              # 0x421e42
        sprite = next_sprite                                                 # 0x421e52-0x421e57
    return None


# ---------------------------------------------------------------- cases: a small script assembler

def assemble(name, items):
    """items: lists of ('w', word) / ('a', label or None) / ('label', key). Returns (fields, offsets)."""
    offsets, position = {}, 0
    for item in items:
        if item[0] == 'label':
            offsets[item[1]] = position
        else:
            position += 2 if item[0] == 'w' else 4
    fields, position = [], 0
    for item in items:
        if item[0] == 'w':
            fields.append([position, 'u16', item[1] & 0xffff])
            position += 2
        elif item[0] == 'a':
            value = 0 if item[1] is None else {'record': name, 'offset': offsets[item[1]]}
            fields.append([position, 'ptr', value])
            position += 4
    return fields, offsets, position


def opcode_word(random, opcode):
    return 0x8000 | opcode | (random.randrange(0, 0x80) << 8 if random.random() < 0.15 else 0)


def random_script(random, body_length, tail):
    """Jumps only go forward, to at most the final frame word, so every step ends."""
    final = body_length                  # label of the final frame word
    items = []

    def target(i):
        return random.randrange(i + 1, final + 1)
    for i in range(body_length):
        items.append(('label', i))
        kind = random.choice(['frame', 'frame', 1, 2, 3, 4, 5, 6, 6, 7, 7, 8, 9, 10, 11, 'nothing'])
        if kind == 'frame':
            items.append(('w', random.choice([random.randrange(0, FRAMES), random.randrange(0, FRAMES + 2)])))
        elif kind == 1:
            items += [('w', opcode_word(random, 1)), ('a', target(i))]
        elif kind == 2:
            items += [('w', opcode_word(random, 2)), ('w', 0)] + [('a', target(i)) for _ in range(3)]
        elif kind == 3:
            items += [('w', opcode_word(random, 3)), ('w', 1), ('a', target(i))]
        elif kind in (4, 5):
            lowest = random.randrange(0, 3)
            items += [('w', opcode_word(random, kind)), ('w', 2), ('w', lowest),
                      ('w', random.randrange(lowest, FRAMES)), ('a', target(i))]
        elif kind == 6:
            variable, value = random.choice([(0, random.randrange(0, 3)), (1, random.randrange(0, 4)),
                                             (2, random.randrange(0, FRAMES)), (3, random.getrandbits(16)),
                                             (-1, random.randrange(0, 3)), (-4, random.randrange(-300, 300)),
                                             (4, random.getrandbits(16))])
            items += [('w', opcode_word(random, 6)), ('w', variable), ('w', value)]
        elif kind == 7:
            variable, lowest, highest = random.choice([
                (0, 0, 2), (1, 0, random.randrange(0, 4)), (2, 0, FRAMES - 1),
                (3, random.randrange(-100, 100), random.randrange(100, 30000)),
                (3, sx16(random.getrandbits(16)), sx16(random.getrandbits(16)))])
            if highest == lowest - 1:
                highest = lowest
            items += [('w', opcode_word(random, 7)), ('w', variable), ('w', lowest), ('w', highest)]
        elif kind == 8:
            items.append(('w', opcode_word(random, 8)))
        elif kind == 9:
            items += [('w', opcode_word(random, 9)), ('w', random.choice([0, 1, 2, 3, random.getrandbits(16)]))]
        elif kind == 10:
            items += [('w', opcode_word(random, 10)), ('w', random.choice([-1, 0, 1, 2, 3]))]
        elif kind == 11:
            items.append(('w', opcode_word(random, 11)))
        else:
            items.append(('w', random.choice([0x8000, 0x800c, 0x80ff, 0xff00, 0x8f0c])))
    items += [('label', final), ('w', random.randrange(0, FRAMES))]
    if tail == 'loop':
        items += [('w', opcode_word(random, 1)), ('a', 0)]
    elif tail == 'null':
        items += [('w', opcode_word(random, 1)), ('a', None)]
    else:
        items.append(('w', opcode_word(random, 8)))
    return items, final


def frame_fields(random):
    fields = []
    for k in range(FRAMES):
        w, h, picture = random.randrange(1, 80), random.randrange(1, 80), 0x1000 + k
        roll = random.random()
        if roll < 0.1:
            picture = 0
        elif roll < 0.2:
            w = h = 0
        fields += [[16 * k + 0, 'i16', random.randrange(-40, 40)], [16 * k + 2, 'i16', random.randrange(-40, 40)],
                   [16 * k + 4, 'i16', w], [16 * k + 6, 'i16', h], [16 * k + 8, 'u32', picture]]
    return fields


def sprite_fields(random, flags, script, current=None, **given):
    values = {0x0: ('u8', flags),
              0x6: ('i32', random.choice([random.randrange(-0x1000, 0x30000), i32(random.getrandbits(32))])),
              0xa: ('i32', random.choice([random.randrange(-0x1000, 0x30000), i32(random.getrandbits(32))])),
              0xe: ('i16', random.randrange(-50, 640)), 0x10: ('i16', random.randrange(-50, 480)),
              0x12: ('i16', random.randrange(0, 100)), 0x14: ('i16', random.randrange(0, 100)),
              0x16: ('ptr', {'record': 'frames', 'offset': 16 * (random.randrange(0, FRAMES) if current is None else current)}),
              0x1a: ('ptr', {'record': 'frames'}),
              0x1e: ('u16', random.choice([0, 1, 1, 2, 3, 0x8000, 0xffff])),
              0x20: ('u16', random.choice([0, 1, 2, 3])),
              0x22: ('i16', random.choice([0, 0, random.randrange(-512, 512), sx16(random.getrandbits(16))])),
              0x24: ('i16', random.choice([0, 0, random.randrange(-512, 512), sx16(random.getrandbits(16))])),
              0x2a: ('i16', random.choice([0, 0, 1, 2, -1, sx16(random.getrandbits(16))])),
              0x2c: ('u16', random.randrange(0, 3)), 0x2e: ('u16', random.randrange(0, 4)),
              0x30: ('u16', random.randrange(0, FRAMES)), 0x32: ('u16', random.getrandbits(16)),
              0x34: ('ptr', script)}
    for offset, value in given.items():
        values[int(offset[1:], 16)] = (values[int(offset[1:], 16)][0], value)
    return [[offset, kind, value] for offset, (kind, value) in sorted(values.items())]


def make_case(random, steps, sprites, scripts, area=None):
    """sprites: list of field lists (without +0x38); scripts: {name: items}."""
    records = {}
    for k, fields in enumerate(sprites):
        following = {'record': 'sprite%d' % (k + 1)} if k + 1 < len(sprites) else 0
        records['sprite%d' % k] = {'size': 0x40, 'fields': fields + [[0x38, 'ptr', following]]}
    for name, items in scripts.items():
        fields, offsets, size = assemble(name, items)
        records[name] = {'size': size, 'fields': fields}
    records['pad'] = {'size': 16}
    records['frames'] = {'size': 16 * FRAMES, 'fields': frame_fields(random)}
    if area is None:
        l, t = random.randrange(-50, 640), random.randrange(-50, 480)
        area = [l, t, l + random.choice([0, random.randrange(0, 300)]), t + random.choice([0, random.randrange(0, 300)])]
    return {'arguments': {'steps': steps},
            'globals': [[SPRITE_LIST_HEAD, 'ptr', {'record': 'sprite0'} if sprites else 0]]
                       + [[AREA + 4 * k, 'i32', v] for k, v in enumerate(area)],
            'records': records,
            'first_seed': random.getrandbits(32)}


def one_script_case(random, note, items, steps=1, flags=4, start=0, **given):
    fields, offsets, size = assemble('script0', items)
    script = {'record': 'script0', 'offset': offsets[start]} if start is not None else 0
    c = make_case(random, steps, [sprite_fields(random, flags, script, **given)], {'script0': items})
    c['note'] = note
    return c


def L(key):
    return ('label', key)


def W(word):
    return ('w', word)


def A(key):
    return ('a', key)


def edge_cases(random):
    yield make_case(random, 1, [], {})
    yield one_script_case(random, 'a frame word: shown, the step ends', [L(0), W(3), W(0x8001), A(0)], _1e=1)
    yield one_script_case(random, 'wait 2: counted down to 1, no word runs', [L(0), W(3), W(0x8001), A(0)], _1e=2)
    yield one_script_case(random, 'wait 0x8000 (negative): words run', [L(0), W(3), W(0x8001), A(0)], _1e=0x8000)
    yield one_script_case(random, 'wait 0: counts to 0xffff (-1), words run', [L(0), W(3), W(0x8001), A(0)], _1e=0)
    yield one_script_case(random, 'flag 4 clear: skipped', [L(0), W(3), W(0x8001), A(0)], flags=0x13, _1e=1)
    yield one_script_case(random, 'no script: only the move part', [L(0), W(3)], start=None, _22=300, _24=-300, _2a=0)
    yield one_script_case(random, 'move delay 2: counted down, no move', [L(0), W(3)], start=None, _22=300, _2a=2)
    yield one_script_case(random, 'move delay -1: moves', [L(0), W(3)], start=None, _22=0, _24=256, _2a=-1)
    yield one_script_case(random, 'no step: no move, no area', [L(0), W(3)], start=None, _22=0, _24=0, _2a=0)
    yield one_script_case(random, 'jump to address 0: the script pointer becomes 0', [L(0), W(0x8001), A(None)], _1e=1)
    yield one_script_case(random, 'words 0x8000, 0x800c, 0x80ff, 0xff00: nothing, then a frame',
                          [L(0), W(0x8000), W(0x800c), W(0x80ff), W(0xff00), W(2), W(0x8001), A(0)], _1e=1)
    yield one_script_case(random, 'opcode with bits 8 to 14 set (0xff01 is opcode 1)',
                          [L(0), W(0xff01), A(1), W(5), L(1), W(4), W(0x8001), A(0)], _1e=1)
    for value in (0, 1, 2):
        yield one_script_case(random, 'switch on variable 0 = %d' % value,
                              [L(0), W(0x8002), W(0), A(1), A(2), A(3), L(1), W(1), L(2), W(2), L(3), W(3),
                               W(0x8001), A(0)], _1e=1, _2c=value)
    for count in (0, 1, 5):
        yield one_script_case(random, 'count down variable 1 = %d' % count,
                              [L(0), W(0x8003), W(1), A(1), W(0x8009), W(7), L(1), W(4), W(0x8001), A(0)],
                              _1e=1, _2e=count)
    for opcode in (4, 5):
        for current, target, lowest, highest in ((2, 2, 0, 5), (2, 4, 0, 5), (0, 4, 0, 5), (5, 1, 0, 5),
                                                 (3, 1, 3, 3), (1, 0, 2, 4), (0, 0xffff, 0, 5)):
            yield one_script_case(random, 'opcode %d: shown %d, variable %d, lowest %d, highest %d'
                                  % (opcode, current, target, lowest, highest),
                                  [L(0), W(0x8000 | opcode), W(2), W(lowest), W(highest), A(1), W(0), L(1), W(5),
                                   W(0x8001), A(0)], _1e=1, _30=target, current=current)
    for variable, value in ((0, 2), (3, 0xffff), (-1, 3), (-4, 0x100), (4, 0x1234), (6, 0x55)):
        yield one_script_case(random, 'set variable %d to 0x%x' % (variable, value),
                              [L(0), W(0x8006), W(variable), W(value), W(1), W(0x8001), A(0)], _1e=1)
    for lowest, highest, note in ((0, 0, 'span 1'), (5, 9, 'span 5'), (-100, 100, 'negative lowest'),
                                  (100, -100, 'span negative: unsigned, the draw itself'),
                                  (-32768, 32767, 'full range'), (10, 9, 'span 0: divide fault')):
        yield one_script_case(random, 'random variable 3 from %d to %d, %s' % (lowest, highest, note),
                              [L(0), W(0x8007), W(3), W(lowest), W(highest), W(1), W(0x8001), A(0)], _1e=1)
    yield one_script_case(random, 'end word: area, free (stubbed), pointer stored past the end word',
                          [L(0), W(0x8008), W(1)], _1e=1, steps=2, _22=100, _2a=0)
    yield one_script_case(random, 'wait n = 5', [L(0), W(0x8009), W(5), W(1), W(0x8001), A(0)], _1e=1)
    yield one_script_case(random, 'wait n = 0', [L(0), W(0x8009), W(0), W(1), W(0x8001), A(0)], _1e=1, steps=3)
    for variable in (-1, 0, 1, 3):
        yield one_script_case(random, 'wait variable %d' % variable,
                              [L(0), W(0x800a), W(variable), W(1), W(0x8001), A(0)], _1e=1, _2e=4, _32=9)
    yield one_script_case(random, 'sound word, then a frame', [L(0), W(0x800b), W(1), W(0x8001), A(0)], _1e=1)
    yield one_script_case(random, 'frame 7 (past the list, zero): the first record',
                          [L(0), W(7), W(0x8001), A(0)], _1e=1)
    for steps in (0, -1, 2, 3):
        yield one_script_case(random, 'steps %d' % steps,
                              [L(0), W(1), W(2), W(0x8007), W(3), W(0), W(50), W(3), W(0x8001), A(0)],
                              steps=steps, _1e=1, _22=-300, _2a=1)


def random_case(random):
    sprites, scripts = [], {}
    for k in range(random.choice([1, 1, 2, 2, 3])):
        name = 'script%d' % k
        items, final = random_script(random, random.randrange(2, 9), random.choice(['loop', 'loop', 'null', 'end']))
        fields, offsets, size = assemble(name, items)
        scripts[name] = items
        start = random.choice([None] + [0] * 4 + [random.randrange(0, final + 1)])
        script = {'record': name, 'offset': offsets[start]} if start is not None else 0
        flags = random.choice([4, 4, 4, 4, 0, 0x14, 0x05])
        sprites.append(sprite_fields(random, flags, script))
    steps = random.choice([1, 1, 1, 1, 2, 3, 0])
    return make_case(random, steps, sprites, scripts)


def cases(random, runs):
    for c in edge_cases(random):
        c.setdefault('note', 'empty sprite list')
        yield c
    for _ in range(runs):
        yield random_case(random)
