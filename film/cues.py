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


def part2(c):
    """scenes 5–10: plantation in Ecuador → fermentation → drying → truck → port → ship route to Europe."""
    at = c.at
    H = c.hold_range
    amb, sfx, mus = [], [], []

    def S(t, name, db=0.0, seed=1, p=0.0):
        sfx.append((t, name, db, seed, p))

    p2a, p2b = H("part2")
    mb0, mb1 = H("map_belgium")
    # ------------------------------------------------ music: Andean flute + guitar, soft travel tune on the map
    mus += [(p2a - 2.0, at(49) - 0.5, "andes_soft", 0.0),
            (at(49) - 2.0, at(55) + 0.5, "ecuador", -1.0),
            (at(55) - 1.0, at(63) + 0.5, "andes_soft", -1.0),
            (at(63) - 1.5, at(66, "Acum") + 0.5, "ecuador", 0.0),
            (at(66, "Acum") - 1.5, mb1 + 1.0, "explore", 0.0)]

    # ------------------------------------------------ ambience
    s_rain0, s_rain1 = 666.42, 673.10
    amb += [(p2a, p2b + 0.5, "map", -6.0),
            (p2b - 0.3, 532.3, "plantation", -1.0),
            (532.2, 623.7, "plantation", -3.0),
            (623.6, 656.6, "farm", -3.0),
            (656.5, s_rain0 + 0.8, "farm", -2.0),
            (at(60, "norii") - 0.3, s_rain1 + 0.3, "rain_leaves", -1.0),
            (s_rain1 - 0.2, 686.7, "farm", -3.0),
            (686.6, 689.9, "road", -1.0),
            (689.8, 708.9, "port", -1.0),
            (708.8, mb1, "waves", -6.0)]

    # ------------------------------------------------ effects
    S(p2a + 0.2, "chime", -6)
    S(p2b - 0.6, "whoosh", -8, 30)
    # scene 5
    S(at(38, "plantație"), "pop", -10, 31)
    S(at(38, "Theobroma") - 0.1, "chime", -8, 32)
    S(at(38, "hrana") - 0.1, "pop", -10, 33)
    S(at(39, "înalt") - 0.1, "zip", -12, 34)                 # ruler slides up
    S(at(40, "patru") - 0.05, "tick", -8, 35)
    S(at(40, "opt") - 0.05, "tick", -8, 36)
    S(at(40, "frunze") - 0.2, "leaves", -6, 37, -0.3)
    S(at(40, "umbra") - 0.3, "leaves", -8, 38, 0.4)
    S(at(40, "tânăr"), "pop", -10, 39)
    S(at(40, "fructe") + 0.1, "chime", -10, 40)
    S(at(40, "florile"), "pop", -9, 41, -0.2)
    S(at(40, "albe"), "pop", -11, 42, 0.2)
    S(at(41, "fructele"), "pop", -10, 43)
    S(at(42, "trunchi"), "pop", -10, 44)
    S(at(42, "ramurile"), "pop", -10, 45)
    for i, key in enumerate(("căldură", "ploaie", "sol", "apă")):
        S(at(42, key), "pop", -9, 46 + i, (i - 1.5) * 0.3)
    S(at(42, "ploaie") + 0.1, "rustle", -10, 50)
    S(at(42, "grijă"), "chime", -10, 51)
    S(at(42, "parrot") if False else 520.6, "parrot", -12, 52, 0.6)
    # scene 6
    S(at(43, "fruct"), "pop", -9, 53)
    S(at(43, "păstaie"), "pop", -10, 54)
    S(at(44, "pepene"), "plop", -8, 55)
    S(at(45, "cincisprezece") - 0.2, "zip", -12, 56)
    S(at(45, "treizeci") - 0.1, "tick", -8, 57)
    for i, key in enumerate(("verde", "galben", "portocaliu", "roșu", "mov")):
        S(at(45, key), "pop", -11, 58 + i, (i - 2) * 0.3)
    S(at(45, "deschidem") + 0.15, "chop", -5, 63)
    S(at(45, "deschidem") + 0.35, "squelch", -6, 64)
    S(at(46, "pulpă"), "pop", -10, 65)
    S(at(47, "gust"), "squelch", -10, 66)
    S(at(48, "douăzeci") - 0.1, "beans", -10, 67)
    S(at(48, "șaizeci") - 0.2, "beans", -8, 68)
    S(at(48, "comoara"), "chime", -8, 69)
    S(at(48, "ciocolata"), "ding", -10, 70)
    # scene 7
    S(at(49, "deodată"), "pop", -10, 71)
    S(at(49, "culoare"), "pop", -10, 72)
    S(at(49, "adulții"), "pop", -10, 73)
    cut = at(49, "Tăiem")
    S(cut + 0.35, "chop", -3, 74)
    S(cut + 1.4, "rustle", -10, 75)
    S(cut + 1.45, "sack", -10, 76)                           # the pod drops on the soft ground
    S(at(49, "grijă"), "pop", -10, 77)
    S(at(51, "desfacem"), "chop", -6, 78)
    S(at(51, "scoatem"), "squelch", -6, 79)
    S(at(51, "scoatem") + 1.0, "bean_pour", -8, 80)
    S(at(51, "Cojile"), "rustle", -8, 81)
    S(at(51, "solul"), "pop", -10, 82)
    for i, key in enumerate(("grele", "periculoase", "școală", "joace")):
        S(at(52, key), "pop", -9, 83 + i, (i - 1.5) * 0.3)
    S(at(52, "joace") + 0.4, "ball", -10, 87)
    S(at(53, "plătită"), "clink", -8, 88)
    S(at(53, "muncii"), "chime", -10, 89)
    S(at(54) - 0.2, "page", -6, 90)
    S(at(54) + 0.8, "pencil", -10, 91)
    # scene 8
    S(at(55, "gust"), "pop", -10, 92)
    S(at(56, "Gustă") + 0.3, "plop", -12, 93)
    S(at(57) - 0.05, "pop", -8, 94)
    S(at(58, "lăzi") - 0.2, "knock", -8, 95)
    S(at(58, "lăzi") + 0.2, "bean_pour", -5, 96)
    S(at(58, "grămezi"), "bean_pour", -8, 97, 0.4)
    S(at(58, "acoperim"), "leaves", -4, 98)
    S(at(58, "zile"), "page", -10, 99)
    t0 = at(58, "Le lăsăm")
    for k in range(7):
        tk = t0 + 0.4 + (at(58, "Boabele") - t0 - 0.4) * (k + 1) / 7
        S(tk, "tick", -12, 100 + k)
    S(at(58, "încălzesc") - 0.2, "hiss", -10, 107)
    S(at(58, "maronii"), "rustle", -10, 108)
    S(at(58, "aromă"), "chime", -9, 109)
    # scene 9
    S(at(59, "întindem"), "bean_pour", -8, 110, -0.2)
    S(at(59, "întoarcem") - 0.2, "rake", -5, 111)
    S(at(59, "săptămână"), "page", -10, 112)
    S(at(60, "norii") + 0.4, "thunder", -6, 113)
    S(at(60, "plouă"), "thunder", -10, 114, -0.4)
    S(at(60, "acoperim") - 0.1, "rustle", -4, 115)
    S(at(60, "acoperim") + 0.6, "rustle", -6, 116, 0.3)
    S(at(61, "alune"), "pop", -10, 117)
    S(at(61, "miros"), "chime", -10, 118)
    n_sacks = 8
    for k in range(n_sacks):
        S(at(62, "saci") + 0.35 + k * 0.5, "sack", -8 - (k % 2) * 2, 119 + k, (k % 3 - 1) * 0.4)
    S(at(62, "gata"), "chime", -8, 128)
    # scene 10
    S(at(63) - 0.6, "truck", -6, 130, -0.2)
    for k in range(3):
        S(at(63) - 0.3 + k * 0.8, "sack", -12, 131 + k, 0.3)
    S(at(63, "Acolo") - 0.2, "crane", -6, 135, -0.3)
    S(at(63, "urcă"), "crane", -9, 136, 0.2)
    S(at(63, "vapoare") + 0.4, "horn", -4, 137, 0.3)
    S(at(64, "săptămâni"), "page", -10, 138)
    S(at(64, "Drum"), "chime", -10, 139)
    S(at(65, "Drum") - 0.3, "parrot", -14, 140, -0.6)
    S(at(66, "Mulțumesc"), "pop", -12, 141)
    S(at(66, "Acum") - 0.3, "unfold", -6, 142)
    S(at(66, "Acum") + 0.3, "horn", -10, 143, 0.0)
    S(at(66, "Atlantic"), "whoosh_long", -6, 144)
    S(at(66, "Europa"), "pop", -10, 145)
    S(at(66, "Următoarea"), "chime", -8, 146)
    S(mb0 + 1.0, "whoosh_long", -8, 147)
    S(mb1 - 1.4, "ding", -8, 148)
    return dict(amb=amb, sfx=sfx, music=mus, start=p2a, end=mb1)


PARTS = {"part1": part1, "part2": part2}
