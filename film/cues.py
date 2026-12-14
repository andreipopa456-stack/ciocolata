"""Sound cue sheets, per part, in FILM seconds. Anchored on the same spoken words the pictures use.
Each cue sheet: amb = [(t0, t1, name, rel_db)], sfx = [(t, name, rel_db, seed, pan)], music = [(t0, t1, style, rel_db)].
rel_db is relative to the base level of that bus (0 = normal)."""
import math


def part1(c):
    at = c.at
    H = c.hold_range
    amb, sfx, mus = [], [], []

    def S(t, name, db=0.0, seed=1, p=0.0):
        sfx.append((t, name, db, seed, p))

    # ------------------------------------------------ music
    gh0 = H("map_ghana")[0]
    ec0 = H("map_ecuador")[0]
    p2 = H("part2")[0]
    s2 = at(3) - 0.5
    mus += [(0.0, s2 + 1.5, "romania", 0.0),
            (s2 - 1.5, gh0 + 1.0, "explore", -1.0),
            (gh0 - 1.0, ec0 + 1.0, "ghana", 0.0),
            (ec0 - 1.0, at(35) - 0.5, "ecuador", 0.0),
            (at(35) - 2.0, p2 + 2.5, "andes_soft", 0.0)]

    # ------------------------------------------------ ambience
    s_winter = at(7, "Atunci") - 0.4
    s_afr = at(7, "Iar") - 0.2 if True else 0
    amb += [(4.0, s2 + 1.0, "room", -6.0), (4.0, s2 + 1.0, "wind_soft", -2.0),
            (s2 - 1.0, 127.4, "room", -8.0),
            (127.4, 133.6, "rainforest", -4.0),
            (133.5, 144.9, "wind_storm", 0.0),
            (144.8, 149.6, "warm", -4.0),
            (153.5, 166.2, "birds", -3.0),
            (166.1, 190.6, "market", -1.0),
            (190.5, 208.6, "farm", -2.0),
            (208.5, 221.9, "rain", -2.0),
            (221.8, 231.6, "city", 0.0),
            (231.5, 237.2, "village", -2.0),
            (237.1, 275.4, "market", -3.0),
            (275.3, 285.2, "market", -8.0),
            (285.1, 328.2, "playground", -3.0),
            (332.1, 357.95, "andes", -2.0),
            (357.9, 369.4, "wind_soft", -8.0),
            (369.3, 397.6, "andes", -1.0),
            (397.5, 404.7, "rainforest", 0.0),
            (404.6, 411.2, "waves", -2.0),
            (411.1, 434.9, "rainforest", -3.0),
            (434.8, 454.1, "warm", -6.0),
            (454.0, at(37, "Acolo") + 0.2, "waves", -2.0)]

    # ------------------------------------------------ effects
    # intro / scene 1
    S(0.4, "chime", -6)
    S(17.4, "rustle", -6, 2)                           # turning the bar over to read the wrapper
    S(at(1, "Pe") - 0.2, "rustle", -4, 3)
    S(at(1, "Ingrediente") - 0.3, "pop", -10, 1)
    S(at(1, "cacao", occ=0), "pop", -8, 2)
    for i, key in enumerate(("Ce", "plantă", "fruct", "unde", "grădina", "cine", "tabletă")):
        try:
            S(at(1, key), "pop", -10, 10 + i, (i % 3 - 1) * 0.5)
        except KeyError:
            pass
    S(at(2, "rucsacul") - 0.1, "zip", -6, 4)
    for i, key in enumerate(("rucsacul", "harta", "globul", "jurnalul")):
        try:
            S(at(2, key), "pop", -10, 20 + i, 0.4)
        except KeyError:
            pass
    S(at(2, "Plecăm") - 0.9, "whoosh", -6, 5, 0.3)
    S(at(2, "Plecăm") - 0.1, "zip", -8, 6)
    S(48.9, "globe", -6, 7)
    S(at(2, "pornit") - 0.1, "whoosh_long", -4, 8)
    S(at(2, "pornit") + 0.45, "chime", -6, 9)
    # scene 2
    S(at(3, "învârt") - 0.1, "globe", -4, 10)
    S(at(3, "desenat"), "pencil", -8, 11)
    S(76.9, "unfold", -6, 12)
    trip = at(4, "lungul")
    for k in range(10):
        S(trip + k * 0.3, "tick", -16, 30 + k, -0.3 + 0.06 * k)
    for key in ("nordică", "sudică"):
        S(at(4, key), "pop", -10, 40)
    S(at(5, "tropicală"), "whoosh", -10, 41)
    for i, key in enumerate(("soarele", "cald", "plouă")):
        S(at(5, key), "pop", -11, 42 + i)
    S(at(6, "Arborele"), "pop", -9, 50)
    S(at(7, "ploaie") - 0.2, "pop", -12, 51)
    # map to Ghana (route)
    S(gh0 + 0.3, "whoosh_long", -6, 60, -0.4)
    S(gh0 + 2.9, "stamp", -2, 61, 0.5)
    # ------------------------------------------------ scene 3 (Ghana)
    S(at(8, "steagul") - 0.1, "flag", -6, 70)
    S(at(9, "Akwaaba") - 0.1, "pop", -9, 71)
    S(at(11, "Bunicul") - 0.1, "page", -6, 72)
    S(at(13, "Capitala") - 0.2, "whoosh", -12, 73)
    S(at(15, "Mango"), "pop", -11, 74, -0.6)
    S(at(15, "papaya"), "pop", -11, 75, -0.2)
    S(at(15, "banane"), "pop", -11, 76, 0.2)
    S(at(15, "ananas"), "pop", -11, 77, 0.6)
    # kente: loom beater
    kt0 = at(17, "Se țese")
    for k in range(8):
        S(kt0 + k * 0.55, "knock", -12, 80 + k, -0.2)
    # school & play: ball bounces synced to the drawing (ph = (T*1.4) % 1, bounce when sin(2π ph)=0)
    p0, p1 = 297.77, 305.24
    k = math.ceil(p0 * 2.8)
    while k / 2.8 < p1:
        S(k / 2.8, "ball", -10, 90 + k % 7, -0.5)
        k += 1
    k = math.ceil(p0 * 5 / (2 * math.pi))
    while k * 2 * math.pi / 5 < p1:
        S(k * 2 * math.pi / 5, "rope", -16, 100 + k % 5, 0.4)
        k += 1
    S(at(19, "fotbal"), "laugh", -8, 110)
    S(at(21, "familie") if True else 0, "pop", -11, 111)
    # map to Ecuador
    S(ec0 + 0.3, "whoosh_long", -6, 120, -0.4)
    S(ec0 + 2.9, "stamp", -2, 121, 0.5)
    # ------------------------------------------------ scene 4 (Ecuador)
    S(at(24, "Steagul") - 0.1, "flag", -6, 130)
    S(at(27, "Ecuatorul") - 0.2, "pencil", -10, 131)
    S(at(31, "papagali"), "parrot", -6, 132, -0.4)
    S(at(31, "maimuțe"), "monkey", -8, 133, 0.0)
    S(at(31, "broaște"), "frog", -6, 134, -0.2)
    S(at(31, "colibri") - 0.2, "hummingbird", -8, 135, 0.5)
    S(at(34, "Cinci") - 0.4, "chime", -10, 136)
    S(at(35, "băutură") - 0.4, "pour", -6, 137)
    S(at(35, "bani") - 0.1, "beans", -6, 138)
    S(at(36, "Incredibil"), "chime", -8, 139)
    S(at(37, "corăbiile") - 0.6, "creak", -8, 140)
    for j in range(4):
        S(at(37, "pună") + j * 0.25 + 0.5, "plop", -10, 141 + j)
    S(at(37, "plantația") - 0.1, "pop", -10, 150)
    return dict(amb=amb, sfx=sfx, music=mus, end=p2)


PARTS = {"part1": part1}
