"""Original optional zero selectors, without changing any supplied card.

Original readswap.f90 SHA256
3ab42ae4ad9a76d96b01d90b173cf821a9add8514620a965bf31eaf874405cf2
sets SWPONDMX and SWDIVIDE to zero before their conditional RDinqr/rdsinr.
MOD_meteo independently applies the same optional SWDIVIDE default. Omission
therefore selects the existing zero process, rather than a new physical option.
Literal selector syntax, duplicates and process bounds remain caller-owned.
"""

DEFAULTS = {'SWPONDMX': 0, 'SWDIVIDE': 0}


def resolve(selectors):
    result = dict(selectors)
    for name, value in DEFAULTS.items():
        result.setdefault(name, value)
    return result
