"""Ported stages, one module per stage of ``stages.STAGES``.

A module named after its stage defines::

    def run(reads: Mapping[str, Arrays], settings: Mapping[str, str],
            year: int) -> Mapping[str, NDArray[Any]]

``reads`` holds the arrays of the stage's boundaries of the dumped century and
``settings`` the prototype's settings by name. The function builds the product stage's
typed inputs from them, runs it, and returns the arrays the stage owns under the names
the prototype's dump gives them.
"""
