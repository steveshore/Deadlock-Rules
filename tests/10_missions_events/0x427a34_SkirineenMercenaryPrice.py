# Formula of 0x427a34 SkirineenMercenaryPrice, from
# rewrite\pseudocode\10_missions_events\0x427a34_SkirineenMercenaryPrice.md
# (written in session 180 lot C as a callee of 0x417800 ComputerPlayerOpeningScriptRun)
# Callee run as its formula file: WholeSquareRoot 0x43f2bc.
# Stubbed on both sides (call and arguments compared): StrengthOfNewUnitOfType 0x423a76 (a battle-system routine with
# no formula file), with the answer used across files (0x41d20c): from the player and the unit type, 10 to 309.
ADDRESS = 0x427a34
KEEP = 20
MERCENARY_TYPES = 0x47826c              # u32, mercenary table + 4 (36-byte records from 0x478268)


def strength_of_new_unit(arguments):
    return ((arguments[0] & 0xff) * 37 + (arguments[1] & 0xff) * 11) % 300 + 10


STUBS = {0x423a76: strength_of_new_unit}


def formula(m, player, offer):
    unit_type = m.u32(u32(MERCENARY_TYPES + i32(offer * 36)))                # 0x427a3b-0x427a3e
    strength = m.call(0x423a76, m.i8(player + 0), unit_type, site=0x427a4d)  # 0x427a45-0x427a4d
    root = m.call(0x43f2bc, i32(strength), site=0x427a53)                    # 0x427a52-0x427a53
    return i32(i32(root + root) * 5)                                         # 0x427a58-0x427a5a


def case(number, offer):
    return {'arguments': {'player': {'record': 'player'}, 'offer': offer},
            'records': {'player': {'size': 0x10, 'fields': [[0, 'i8', number]]}}}


def cases(random, runs):
    for offer in range(11):
        c = case(offer % 7, offer)
        c['note'] = 'offer %d, the exe\'s mercenary table' % offer
        yield c
    c = case(-1, 0)
    c['note'] = 'player number -1 (sign-extended, then passed)'
    yield c
    for _ in range(runs):
        yield case(random.choice([random.randrange(7), random.randrange(-128, 128)]), random.randrange(11))
