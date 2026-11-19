"""Ported stages, one module per stage of ``stages.STAGES``.

A module named after its stage defines::

    def run(reads: Mapping[str, Boundary], settings: Mapping[str, str],
            year: int) -> Mapping[str, NDArray[Any]]

``reads`` holds every boundary the prototype reached up to the stage's own and
``settings`` the prototype's settings by name. The function builds the product stage's
typed inputs from them, runs it, and returns the arrays the stage owns under the names
the prototype's dump gives them.

A module may also define ``OWNS`` (the arrays of its boundary the stage owns, where the
boundary holds other stages' arrays too) and ``CLOSE`` (owned arrays that are sums of
floats, compared within the tolerance); the commit that sets them says why. Lists that
are not arrays (wars, marches, houses, risings) come with each boundary:
``reads["relations"].lists()``. From its own boundary a case may take only what a
stage not yet ported made, and says so; never an array it owns.
"""
