"""Sound sets of a scenario: six defaults that read differently, and a set drawn by hash
for a people that names none (ADR-0165).

The defaults are invented: each borrows the feel of a family of languages without its
words. Endings are given for towns, kingdoms, houses, families and persons; any other
kind takes the bare stem until a package gives it endings.
"""

from collections.abc import Sequence

from map_maker.history.domain import chance
from map_maker.history.domain.ids import Identity
from map_maker.history.domain.names import SHAPES, SOUNDS_KIND, SoundSet

GENERATED = chance.salt("history.names.sounds")  # the parts of a people's drawn sound set


def _set(key: str, onsets: str, vowels: str, codas: str, patterns: str,
         length: tuple[int, int], **endings: Sequence[str]) -> SoundSet:
    return SoundSet(Identity(SOUNDS_KIND, key), tuple(onsets.split()), tuple(vowels.split()),
                    tuple(codas.split()), tuple(patterns.split()), length,
                    {kind: tuple(values) for kind, values in endings.items()})


DEFAULT_SOUND_SETS: tuple[SoundSet, ...] = (
    _set("river",  # soft lowland: Aldwick, Marrow, House Brandley
         "b d f g h l m r r s t w w br st th", "a a e e i o o u ea",
         "n n l ll r rd rn ld m sh ck th nd st", "OV OVC OVC OVC VC", (1, 2),
         town=("{name}", "{name}ford", "{name}ton", "{name}by", "{name}wick", "{name}ham",
               "{name}mere", "{name}bridge", "{name}stead", "{name}well", "{name}dale"),
         kingdom=("{name}", "{name}land", "{name}mark", "{name}ria"),
         house=("House {name}", "House {name}", "House {name}ley"),
         family=("{name}", "{name}son", "{name}er", "{name}ley", "{name}wood", "{name}ton"),
         person=("{name}", "{name}", "{name}ric", "{name}wyn", "{name}a")),
    _set("stone",  # hard and close: Grundgard, Thrak, Clan Durnhold
         "b d g k t th br dr gr kr gl str h m n", "a a o o u u i e au",
         "k r rk rn rm nd m n d l ld rg sh", "OVC OVC OVC OV VC", (1, 2),
         town=("{name}", "{name}", "{name}gard", "{name}dun", "{name}hold", "{name}dal",
               "{name}grund", "{name}deep"),
         kingdom=("{name}", "{name}heim", "{name}rak", "{name}und"),
         house=("House {name}", "Clan {name}"),
         family=("{name}", "{name}sson", "{name}rek", "{name}dur"),
         person=("{name}", "{name}in", "{name}ur", "{name}a")),
    _set("sun",  # open and long: Qasirah, Zahiran, the Haramids
         "s z m n k q h sh r t j d b f kh y", "a a a a i i i u u aa ai",
         "n r m sh l d z b", "OV OV OVC OVC V", (2, 3),
         town=("{name}", "{name}", "{name}ar", "{name}esh", "{name}ira", "{name}un", "{name}ah"),
         kingdom=("{name}", "{name}iya", "{name}ur"),
         house=("House {name}", "House of {name}", "the {name}ids"),
         family=("{name}", "{name}i", "{name}ar"),
         person=("{name}", "{name}a", "{name}im", "{name}ir")),
    _set("leaf",  # liquid and light: Elenost, Sirion, House Thalien
         "l l n s th f v r m h gl c", "a a e e e i i i o ae ia",
         "l n r s th nd l", "OV OV OVC V VC", (2, 3),
         town=("{name}", "{name}", "{name}ost", "{name}iel", "{name}ond", "{name}wen",
               "{name}ath", "{name}las"),
         kingdom=("{name}", "{name}or", "{name}ion", "{name}eth", "{name}nor"),
         house=("House {name}", "the House of {name}"),
         family=("{name}", "{name}dir", "{name}ion"),
         person=("{name}", "{name}iel", "{name}or", "{name}ien", "{name}as")),
    _set("isle",  # open syllables only: Kalauha, Moaveli, House Tepani
         "k l m n p h w t v r", "a a a e e i i o o u au",
         "", "OV OV OV OV V", (2, 3),
         town=("{name}", "{name}", "{name}", "{name}ka", "{name}ua", "{name}ko"),
         kingdom=("{name}", "{name}una", "{name}oa"),
         house=("House {name}",),
         family=("{name}",),
         person=("{name}",)),
    _set("ash",  # harsh and guttural: Ghazgul, Durzak, Clan Throk
         "g gh k kh z b d r sh n m t gr dr v", "a a u u o o i e",
         "k g z sh rg kh m t r rz zg l n sk", "OVC OVC OVC OV VC", (1, 3),
         town=("{name}", "{name}", "{name}gul", "{name}tash", "{name}ok", "{name}dur",
               "{name}ash", "{name}kar"),
         kingdom=("{name}", "{name}gor", "{name}ruk", "{name}kai"),
         house=("Clan {name}", "House {name}"),
         family=("{name}", "{name}ak", "{name}gash"),
         person=("{name}", "{name}ak", "{name}ug", "{name}a")),
)

_SINGLE_ONSETS = ("b", "d", "f", "g", "h", "j", "k", "l", "m", "n", "p", "r", "s", "t", "v",
                  "w", "z")
_CLUSTER_ONSETS = ("br", "bl", "ch", "cr", "dr", "fr", "gl", "gr", "kh", "pr", "sh", "sk", "sl",
                   "st", "th", "tr", "vr", "zh")
_SINGLE_VOWELS = ("a", "e", "i", "o", "u")
_PAIRED_VOWELS = ("ae", "ai", "au", "ea", "ei", "ia", "io", "oa", "ou")
_SINGLE_CODAS = ("d", "g", "k", "l", "m", "n", "r", "s", "t")
_CLUSTER_CODAS = ("ld", "nd", "ng", "nk", "nt", "rd", "rk", "rn", "rs", "rt", "sh", "st", "th")
_LENGTHS = ((1, 2), (2, 2), (2, 3), (1, 3))


class _Draws:
    """Uniform numbers for one people, drawn in a fixed order under one salt."""

    def __init__(self, people: Identity, seed: int) -> None:
        self._people = people
        self._seed = seed
        self._count = 0

    def __call__(self) -> float:
        value = chance.uniform(self._people, self._count, GENERATED, self._seed)
        self._count += 1
        return value

    def between(self, least: int, most: int) -> int:
        return least + int(self() * (most - least + 1))

    def some[T](self, pool: Sequence[T], count: int) -> tuple[T, ...]:
        """``count`` items of ``pool`` in its order, chosen without repeats."""
        ranks = [self() for _ in pool]
        chosen = sorted(sorted(range(len(pool)), key=ranks.__getitem__)[:count])
        return tuple(pool[index] for index in chosen)


def generated_sound_set(identity: Identity, people: Identity, seed: int) -> SoundSet:
    """A sound set for ``people``, drawn by hash of its identity under the names stage
    seed; ``identity`` is the set's own."""
    draw = _Draws(people, seed)
    singles = draw.some(_SINGLE_ONSETS, draw.between(7, 11))
    onsets = singles + singles + draw.some(_CLUSTER_ONSETS, draw.between(0, 3))
    vowels = (draw.some(_SINGLE_VOWELS, draw.between(4, 5))
              + draw.some(_PAIRED_VOWELS, draw.between(0, 1)))
    single_codas = draw.some(_SINGLE_CODAS, draw.between(3, 6)) if draw() < 0.8 else ()
    codas = (single_codas + draw.some(_CLUSTER_CODAS, draw.between(0, 2))
             if single_codas else ())
    shapes = ["OV", "OV"] + [shape for shape in SHAPES[:1] if draw() < 0.5]
    if codas:
        shapes += ["OVC"] + [shape for shape in SHAPES[2:3] if draw() < 0.5]
    length = _LENGTHS[int(draw() * len(_LENGTHS))]

    def syllable(shape: str) -> str:
        parts = (singles if "O" in shape else (), vowels, single_codas if "C" in shape else ())
        return "".join(part[int(draw() * len(part))] for part in parts if part)

    closed = "OVC" if codas else "OV"
    suffixes = [syllable(draw.some(("OV", closed, "VC" if codas else "V"), 1)[0])
                for _ in range(3)]
    return SoundSet(
        identity, onsets, vowels, codas, tuple(shapes), length,
        {"town": ("{name}", "{name}", *(f"{{name}}{suffix}" for suffix in suffixes)),
         "kingdom": ("{name}", "{name}", f"{{name}}{syllable('V' + ('C' if codas else ''))}"),
         "house": ("House {name}",),
         "family": ("{name}", "{name}", f"{{name}}{syllable(closed)}"),
         "person": ("{name}", f"{{name}}{syllable('V')}")})
