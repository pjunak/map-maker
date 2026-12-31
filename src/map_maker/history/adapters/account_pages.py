"""The text of an account (LW-G3), as Markdown for the players."""

from map_maker.history.adapters.pages import told_text
from map_maker.history.domain.knowledge import Level
from map_maker.history.domain.text import with_article
from map_maker.history.pipeline.accounts import Sketch
from map_maker.history.pipeline.pages import EntityPage


def account_text(sketch: Sketch) -> str:
    """What the party learned of a thing: of a rumour of one that is no event only its kind; what
    has no page of its own is told by the owner's text, else by its kind."""
    if sketch.page is not None and not (
            sketch.level is Level.RUMOUR and isinstance(sketch.page, EntityPage)):
        return told_text(sketch.page, sketch.pages, sketch.level, sketch.there)
    if sketch.own and sketch.level is not Level.RUMOUR:
        return f"{sketch.own}\n"
    kind = with_article(sketch.kind)
    return f"{kind[0].upper()}{kind[1:]}.\n"
