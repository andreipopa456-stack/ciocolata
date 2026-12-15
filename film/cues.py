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


def part3(c):
    """scenes 11–18: Belgium, Brussels, the chocolate factory; map home."""
    at = c.at
    H = c.hold_range
    amb, sfx, mus = [], [], []

    def S(t, name, db=0.0, seed=1, p=0.0):
        sfx.append((t, name, db, seed, p))

    mb1 = H("map_belgium")[1]
    h0, h1 = H("map_home")
    s_sq = at(68) + 0.9
    s_wash = at(69) - 0.3
    s_hall = at(70, "Într") - 0.2
    # ------------------------------------------------ music
    mus += [(mb1 - 2.0, s_wash + 0.5, "romania", -2.0),
            (s_wash - 1.0, at(75) + 0.5, "factory", 0.0),
            (at(75) - 1.5, at(79) + 0.5, "factory_soft", -1.0),
            (at(79) - 1.0, at(87) + 0.5, "factory", -1.0),
            (at(87) - 1.0, at(98) + 0.5, "factory_soft", 0.0),
            (at(98) - 1.0, h0 + 1.0, "factory", 0.0),
            (h0 - 1.0, h1 + 2.5, "explore", 0.0)]
    # ------------------------------------------------ ambience
    amb += [(mb1 - 0.5, at(67, "Steagul"), "map", -6.0),
            (at(67, "Steagul") - 0.3, s_sq + 0.3, "wind_soft", -6.0),
            (s_sq - 0.2, at(68, "Chiar") + 0.3, "square", -2.0),
            (at(68, "Chiar") - 0.3, s_wash + 0.3, "room", -8.0),
            (s_wash - 0.2, s_hall + 0.3, "hygiene", -3.0),
            (s_hall - 0.3, h0 + 0.3, "factory", -2.0),
            (h0 - 0.3, h1, "map", -6.0)]
    # ------------------------------------------------ effects
    # scene 11
    S(at(67, "Belgia"), "pop", -9, 150)
    S(at(67, "mică"), "pop", -11, 151)
    S(at(67, "vestul") - 0.1, "whoosh", -10, 152)
    S(at(67, "Bruxelles"), "ding", -10, 153)
    S(at(67, "Steagul") - 0.2, "flag", -6, 154)
    for i, key in enumerate(("negru", "galben", "roșu")):
        S(at(67, key), "pop", -9, 155 + i, (i - 1) * 0.4)
    S(at(68, "Marie"), "pop", -11, 158)
    S(at(68, "cunoscută"), "chime", -10, 159)
    S(at(68, "Chiar") - 0.1, "unfold", -8, 160)
    S(at(68, "pralinele"), "pop", -8, 161)
    S(at(68, "umplutură"), "squelch", -12, 162)
    S(at(69) - 0.2, "knock", -10, 163, -0.3)
    S(at(70, "spălăm") - 0.2, "water", -4, 164, -0.4)
    S(at(70, "spălăm") + 0.1, "pop", -11, 165, 0.5)
    S(at(70, "halatul") - 0.1, "rustle", -6, 166)
    S(at(70, "halatul") + 0.2, "chime", -10, 167)
    S(at(70, "boneta"), "pop", -11, 168, 0.5)
    S(s_hall, "whoosh", -10, 169)
    S(at(70, "curat"), "chime", -9, 170)
    S(at(70, "atingem"), "pop", -9, 171, 0.5)
    S(at(70, "repede"), "pop", -10, 172, -0.5)
    S(s_hall + 0.4, "drum", -12, 173, -0.5)
    # scene 12
    S(at(71, "sosit") - 0.6, "conveyor", -10, 174, -0.4)
    S(at(71, "sosit"), "sack", -10, 175, -0.6)
    S(at(71, "curățăm") - 0.3, "rattle" if False else "beans", -6, 176)
    S(at(71, "curățăm") + 0.7, "beans", -8, 177, 0.2)
    S(at(71, "praf"), "pop", -12, 178)
    S(at(71, "pietricele"), "tick", -8, 179)
    S(at(71, "sortăm") - 0.2, "conveyor", -8, 180)
    S(at(71, "sortăm") + 0.5, "pop", -11, 181, -0.4)
    S(at(71, "sortăm") + 0.8, "pop", -11, 182, 0.4)
    S(at(71, "Pe urmă") - 0.1, "drum", -4, 183, -0.2)
    S(at(71, "cuptoare"), "pop", -11, 184)
    S(at(72, "miroase"), "chime", -9, 185)
    S(at(73) - 0.3, "drum", -10, 186, -0.5)
    S(at(73, "temperatura"), "pop", -10, 187)
    S(at(73, "timpul"), "tick", -6, 188)
    S(at(73, "timpul") + 0.5, "tick", -8, 189)
    S(at(73, "gustul"), "pop", -10, 190)
    # scene 13
    S(at(74, "spargem") - 0.05, "snap", -4, 191)
    S(at(74, "coaja"), "rustle", -10, 192)
    S(at(74, "miez"), "beans", -10, 193)
    S(at(74, "Le măcinăm") - 0.3, "grinder", -4, 194)
    S(at(74, "Le măcinăm") + 3.6, "grinder", -6, 195)
    S(at(74, "încălzește"), "pop", -11, 196)
    S(at(74, "devine") - 0.3, "flow", -5, 197, 0.3)
    S(at(74, "masa"), "chime", -10, 198)
    S(at(76, "amară"), "pop", -9, 199)
    S(at(76, "zahăr"), "pop", -10, 200)
    S(at(77, "Bine"), "chime", -12, 201)
    S(at(78, "presarea") - 0.1, "press", -4, 202, -0.3)
    S(at(78, "untul"), "flow", -10, 203, 0.2)
    S(at(78, "untul"), "pop", -10, 204)
    S(at(78, "pudra"), "pop", -10, 205)
    S(at(78, "prăjituri"), "pop", -11, 206, 0.4)
    S(at(78, "cacaua"), "pop", -11, 207, 0.6)
    # scene 14
    for i, key in enumerate(("masă", "unt", "zahăr", "lapte")):
        S(at(79, key), "pop", -8, 208 + i, (i - 1.5) * 0.3)
    S(at(80) - 0.2, "rustle", -6, 212)
    for i in range(4):
        S(at(80, "Exact") + 0.25 * i, "tick", -10, 213 + i)
    S(at(81, "trestie"), "leaves", -10, 217, -0.5)
    S(at(81, "sfeclă"), "pop", -10, 218)
    S(at(81, "România"), "flag", -10, 219)
    S(at(81, "vaci"), "pop", -10, 220, 0.3)
    S(at(81, "Cât"), "zip", -12, 221, 0.5)
    # scene 15
    S(at(82, "Ghici"), "pop", -9, 222)
    S(at(83, "trei"), "pop", -9, 223)
    S(at(84, "Bravo"), "ding", -8, 224)
    for i, key in enumerate(("neagră", "lapte", "albă")):
        S(at(84, key), "pop", -8, 225 + i, (i - 1) * 0.5)
    S(at(86, "unt"), "ding", -12, 228)
    S(at(86, "masă"), "pop", -10, 229)
    S(at(86, "ambalaj"), "rustle", -8, 230)
    S(at(86, "mare") - 0.1, "whoosh", -10, 231)
    # scene 16
    S(at(87, "amestecăm") - 0.2, "mixer", -7, 232, -0.5)
    S(at(87, "rafinăm") - 0.2, "rollers", -4, 233, 0.2)
    S(at(87, "rafinăm") + 3.6, "rollers", -6, 234, 0.2)
    S(at(87, "fine"), "chime", -12, 235, 0.5)
    S(at(89, "conșarea") - 0.3, "mixer", -4, 236, -0.4)
    S(at(89, "conșarea") + 3.5, "mixer", -6, 237, -0.4)
    S(at(89, "ore"), "tick", -8, 238)
    for k in range(6):
        S(at(89, "ore") + 0.2 + k * 0.12, "tick", -14, 239 + k)
    S(at(89, "zile"), "page", -10, 245)
    S(at(89, "mătasea"), "whoosh", -12, 246)
    S(at(90, "Bine"), "pop", -12, 247)
    # scene 17
    S(at(91, "Încălzim"), "pop", -10, 248)
    S(at(91, "răcim"), "cold", -12, 249)
    S(at(91, "lucioasă"), "chime", -8, 250)
    S(at(91, "crac") - 0.05, "snap", -2, 251)
    S(at(92, "crac") - 0.15, "snap", 0, 252)
    S(at(93, "turnată") - 0.5, "flow", -3, 253, -0.3)
    for i, key in enumerate(("nuci", "alune", "stafide")):
        S(at(93, key), "plop", -10, 254 + i, (i - 1) * 0.4)
    S(at(93, "scuturate"), "taps", -5, 257)
    S(at(93, "scuturate") + 1.6, "taps", -7, 258)
    S(at(94) - 0.3, "conveyor", -10, 259)
    S(at(95, "tunel") - 0.3, "cold", -4, 260)
    S(at(95, "tunel") + 2.6, "cold", -6, 261)
    S(at(96, "lichidă"), "pop", -10, 262)
    S(at(96, "solidă"), "ding", -10, 263)
    S(at(97, "Exact"), "ding", -12, 264)
    S(at(97, "întoarcem") - 0.1, "whoosh", -10, 265)
    S(at(97, "întoarcem") + 0.7, "knock", -6, 266)
    S(at(97, "întoarcem") + 0.9, "knock", -8, 267, 0.3)
    # scene 18
    S(at(98) - 0.3, "conveyor", -8, 268)
    S(at(98, "învelite") - 0.1, "wrap", -4, 269)
    S(at(98, "etichetă"), "pop", -9, 270)
    S(at(98, "cutii") + 0.5, "box", -4, 271, 0.3)
    S(at(98, "cutii") + 0.9, "box", -6, 272, 0.6)
    S(at(98, "magazine") - 0.1, "whoosh", -10, 273)
    S(at(98, "magazine") + 0.3, "truck", -10, 274, -0.3)
    S(at(99, "România"), "pop", -10, 275)
    S(at(100, "măsură"), "chime", -8, 276)
    # map home
    S(h0 + 0.2, "unfold", -8, 277)
    S(h0 + 0.5, "whoosh_long", -6, 278)
    S(h1 - 1.1, "stamp", -4, 279)
    return dict(amb=amb, sfx=sfx, music=mus, start=mb1, end=h1)


def part4(c):
    """scene 19: home, journal, recap, the five questions (with thinking pauses), sharing, final message, outro."""
    at = c.at
    H = c.hold_range
    amb, sfx, mus = [], [], []

    def S(t, name, db=0.0, seed=1, p=0.0):
        sfx.append((t, name, db, seed, p))

    h1 = H("map_home")[1]
    o0, o1 = H("outro")
    qs = [(104, "q1", at(104, "Pe")), (105, "q2", at(105)), (106, "q3", at(106)), (107, "q4", at(107, "au")),
          (108, "q5", at(108))]
    q5_end = H("q5")[1]
    # ------------------------------------------------ music
    mus += [(h1 - 2.0, at(102) + 0.5, "romania", -2.0),
            (at(102) - 1.0, at(103) + 0.5, "explore", -1.0),
            (at(103) - 1.0, q5_end + 0.8, "gentle", 0.0),
            (q5_end - 0.5, o1, "finale", 0.0)]
    # ------------------------------------------------ ambience
    amb += [(h1 - 0.3, at(102) - 0.2, "room", -8.0),
            (at(101, "jurnalul") - 0.5, at(102) - 0.2, "wind_soft", -12.0),
            (q5_end - 0.3, at(110) + 0.3, "room", -8.0),
            (at(110) - 0.3, o0 + 0.5, "map", -8.0)]
    # ------------------------------------------------ effects
    S(h1 + 0.25, "pop", -9, 300)
    S(at(101, "jurnalul") - 0.4, "unfold", -8, 301)
    for i, k in enumerate(("Ghana", "Ecuador", "Belgia", "iată")):
        S(at(101, k) - 0.3, "page", -4, 302 + i)
    S(at(101, "Africa"), "pop", -11, 306)
    S(at(101, "America"), "pop", -11, 307)
    S(at(101, "vaporul"), "horn", -16, 308, 0.3)
    S(at(101, "România", occ=1) - 0.1, "chime", -9, 309)
    keys = ["Arborele", "calde", "culese", "scoase", "fermentate", "uscate", "vaporul", "fabrică", "curățate",
            "prăjite", "măcinate", "amestecate", "turnate", "răcite", "ambalate"]
    for i, k in enumerate(keys):
        S(at(102, k), "pop", -11, 310 + i, (i % 8 - 3.5) / 5)
    S(at(102, "ambalate") + 0.6, "chime", -9, 326)
    S(at(103, "rândul"), "chime", -8, 327)
    for i, (ln, hk, q0) in enumerate(qs):
        S(q0 - 0.45, "ding", -6, 330 + i)
        h0 = H(hk)[0]
        S(h0 + 0.3, "tick", -18, 340 + i)
    S(at(109, "adus"), "rustle", -8, 350)
    S(at(109, "împărțim") - 0.1, "snap", -4, 351)
    S(at(109, "bucățică") + 0.2, "snap", -8, 352, -0.4)
    S(at(109, "bucățică") + 0.6, "snap", -9, 353, 0.4)
    for i, k in enumerate(("zahăr", "măsură", "spălăm", "aruncăm")):
        S(at(109, k), "pop", -10, 354 + i, (i - 1.5) / 3)
    S(at(109, "munca"), "chime", -9, 358)
    S(at(110) - 0.1, "whoosh_long", -9, 360)
    S(at(110, "oameni"), "pop", -11, 361)
    S(at(110, "Acum") - 0.1, "whoosh", -10, 362)
    for i, k in enumerate(("natură", "muncă", "pricepere", "prietenie")):
        S(at(110, k, occ=1 if k == "natură" else 0), "chime", -9, 363 + i)
    S(o0 + 0.4, "whoosh", -10, 368)
    for i in range(5):
        S(o0 + 0.6 + i * 0.2, "pop", -12, 370 + i, (i - 2) / 3)
    S(o0 + 2.0, "ding", -8, 376)
    return dict(amb=amb, sfx=sfx, music=mus, start=h1, end=o1)


PARTS = {"part1": part1, "part2": part2, "part3": part3, "part4": part4}


def full(c):
    """the whole film: all part sheets merged on the absolute film timeline."""
    out = dict(amb=[], sfx=[], music=[], start=0.0, end=None)
    for name in ("part1", "part2", "part3", "part4"):
        sh = PARTS[name](c)
        for k in ("amb", "sfx", "music"):
            out[k] += sh[k]
        out["end"] = sh["end"]
    return out


PARTS["full"] = full
