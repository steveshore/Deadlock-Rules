# Formula of 0x43f2bc WholeSquareRoot, from rewrite\pseudocode\04_economy\0x43f2bc_WholeSquareRoot.md
# The count ends only while r x r has not wrapped: values of 46340 x 46340 (2,147,395,600) and above (in size)
# run on to the block limit in the exe, so the cases stay below that.
ADDRESS = 0x43f2bc
KEEP = 40


def formula(m, value):
    n = value                                                        # 0x43f2c0
    negative = 0                                                     # 0x43f2c3
    if n < 0:                                                        # 0x43f2c5-0x43f2c7
        n = i32(0 - n)                                               # 0x43f2c9
        negative = 1                                                 # 0x43f2cb
    r = 0                                                            # 0x43f2d0
    if n > r:                                                        # 0x43f2d2-0x43f2d4 (n <= r goes to sign)
        while True:
            square = i32(r * r)                                      # 0x43f2d6-0x43f2d8
            if n < square:                                           # 0x43f2db-0x43f2dd
                r = r - 1                                            # 0x43f2df
                break                                                # 0x43f2e0
            r = r + 1                                                # 0x43f2e2
            if not n > r:                                            # 0x43f2e3-0x43f2e5
                break
    if negative != 0:                                                # 0x43f2e7-0x43f2eb
        r = i32(0 - r)
    return r


def cases(random, runs):
    for v in (0, 1, 2, 3, 4, 5, 8, 9, 10, 15, 16, 17, 99, 100, 101, 32767, -1, -2, -3, -4, -9, -10, -32768,
              -2 ** 31, 2147395599, -2147395599):
        yield {'arguments': {'value': v}, 'note': 'value %d' % v}
    for _ in range(runs):
        yield {'arguments': {'value': random.choice([random.randrange(-40, 200), random.randrange(-32768, 32768),
                                                     random.randrange(-2147395599, 2147395600)])}}
