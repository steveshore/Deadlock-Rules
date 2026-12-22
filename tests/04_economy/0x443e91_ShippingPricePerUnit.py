# Formula of 0x443e91 ShippingPricePerUnit, from rewrite\pseudocode\04_economy\0x443e91_ShippingPricePerUnit.md
# (spec F22.1). A tier above 3 starts from a stack word the routine never wrote: the harness reports
# that as a note, and the formula has no value for it, so such tiers are not among the cases.
ADDRESS = 0x443e91
KEEP = 40
TRANSPORTERS_KNOWN_BY = 0x499134        # i16, technology 34
HOVERWAY_KNOWN_BY = 0x498dc4            # i16, technology 12
PLAYER_RACE = 0x4ed50e                  # i8, player records of 0x25e bytes
RACE_ROW_47 = 0x4b8892                  # i16 per race: shipping price change


def formula(m, tier, player):
    bit = u32(1 << (player & 31))                                    # shl by cl: the count is taken modulo 32
    if bit & u32(m.i16(TRANSPORTERS_KNOWN_BY)) != 0:                 # 0x443e9b-0x443ead
        return 0                                                     # 0x443eaf-0x443eb1
    nearest = 1                                                      # 0x443eb3
    if bit & u32(m.i16(HOVERWAY_KNOWN_BY)) == 0:                     # 0x443eb8-0x443ecc
        nearest = 2
    if tier == 0:
        price = nearest                                              # 0x443edf
    elif tier == 1:
        price = 3                                                    # 0x443ee4
    elif tier == 2:
        price = 4                                                    # 0x443eed
    elif tier == 3:
        price = 5                                                    # 0x443ef6
    else:
        raise ValueError('tier above 3: the price starts from an unset stack word')
    race = m.i8(PLAYER_RACE + player * 0x25e)
    price = i32(price + m.i16(RACE_ROW_47 + race * 2))               # 0x443efd-0x443f13
    if price < 0:                                                    # 0x443f16-0x443f2b
        price = 0
    return price


def case(tier, player, transporters, hoverway, race, change):
    return {'arguments': {'tier': tier, 'player': player},
            'globals': [[TRANSPORTERS_KNOWN_BY, 'i16', transporters], [HOVERWAY_KNOWN_BY, 'i16', hoverway],
                        [PLAYER_RACE + player * 0x25e, 'i8', race], [RACE_ROW_47 + race * 2, 'i16', change]]}


def cases(random, runs):
    for tier in range(4):
        for known in (0, 1):
            for change in (-1, 0):
                c = case(tier, 2, 0, known << 2, 0, change)
                c['note'] = 'tier %d, Hoverway %s, race change %d' % (tier, 'known' if known else 'not known', change)
                yield c
    c = case(1, 3, 1 << 3, 0, 1, 0)
    c['note'] = 'Transporters known'
    yield c
    c = case(0, 7, -0x8000, 0, 1, 0)
    c['note'] = 'player 7 does not know it; bit 15 is set (the known-by word is sign-extended)'
    yield c
    c = case(3, 1, 0, 0, 6, -32768)
    c['note'] = 'a change that takes the price below 0'
    yield c
    c = case(3, 1, 0, 0, 6, 32767)
    c['note'] = 'the largest change'
    yield c
    for _ in range(runs):
        yield case(random.randrange(4), random.randrange(8), random.getrandbits(16), random.getrandbits(16),
                   random.randrange(7), random.choice([-1, 0, 0, random.randrange(-8, 9), sx16(random.getrandbits(16))]))
