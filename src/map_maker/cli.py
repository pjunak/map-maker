"""Command-line entry point for Map Maker."""

import argparse
import json
import sys
from collections.abc import Callable, Sequence
from pathlib import Path
from typing import TYPE_CHECKING

from map_maker import __version__
from map_maker.terrain.domain.wonders import WONDER_KINDS, wonder_kinds

if TYPE_CHECKING:
    from map_maker.history.application.campaign import Written
    from map_maker.history.application.knowledge import Exported


def create_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="map-maker",
        description="Local-first worldbuilding and tabletop utilities.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")

    commands = parser.add_subparsers(dest="tool", title="tools")
    terrain = commands.add_parser(
        "terrain",
        help="Open the desktop app.",
        description="Open the desktop app.",
    )
    terrain.set_defaults(_command_parser=terrain)
    terrain_commands = terrain.add_subparsers(dest="terrain_command", title="terrain commands")
    gui = terrain_commands.add_parser(
        "gui",
        help="Open the desktop app on a world.",
        description="Import an SVG world map or open a saved world, build its planet, explore "
                    "its maps and open history builds of it.",
    )
    opened = gui.add_mutually_exclusive_group()
    opened.add_argument("--world", type=Path, help="Open a portable .world.json world project.")
    opened.add_argument("--planet", type=Path,
                        help="Open a completed planet build with its world.")
    gui.set_defaults(_handler=_run_terrain_gui)
    world = commands.add_parser(
        "world", help="Build and inspect worlds: source maps, planets, regions and map views.")
    world.set_defaults(_command_parser=world)
    world_commands = world.add_subparsers(dest="world_command", title="world commands")
    inspect = world_commands.add_parser("inspect", help="Validate and summarize a saved world map.")
    inspect.add_argument("project", type=Path, help="Portable .world.json project.")
    inspect.set_defaults(_handler=_run_world_inspect)
    context = world_commands.add_parser("context", help="Generate spherical geographic context.")
    context.add_argument("project", type=Path, help="Portable .world.json project.")
    context.add_argument("--output", type=Path, required=True,
                         help="New context directory (must not exist).")
    context.add_argument("--latitude-cells", type=int, default=180,
                         help="Latitude rows, 4-360; twice as many longitude columns; default 180.")
    context.set_defaults(_handler=_run_world_context)
    verify_context = world_commands.add_parser(
        "inspect-context", help="Verify and inspect a completed geographic context.")
    verify_context.add_argument("context", type=Path, help="Context directory or context.json.")
    verify_context.set_defaults(_handler=_run_world_context_inspect)
    geology = world_commands.add_parser(
        "inspect-geology", help="Resolve and inspect authored geology inputs.")
    geology.add_argument("recipe", type=Path, help="Portable .geology.json recipe.")
    geology.set_defaults(_handler=_run_world_geology_inspect)
    refine = world_commands.add_parser(
        "refine-coast",
        help="Export the coast as zoomed maps draw it into a new SVG source map.",
    )
    refine.add_argument("project", type=Path, help="Portable .world.json project.")
    refine.add_argument("--output", type=Path, required=True, help="New .svg file.")
    refine.add_argument("--seed", type=int, default=20261006,
                        help="The planet's master seed; the coast detail depends on it.")
    refine.add_argument("--detail-km", type=float, default=10.0,
                        help="Finest coast wavelength to draw (km).")
    refine.set_defaults(_handler=_run_world_refine_coast)
    coast = world_commands.add_parser(
        "coast", help="Preview inlets, headlands and islands for a planet build, or save a new SVG."
    )
    coast.add_argument("build", type=Path, help="Completed planet directory or manifest.json.")
    coast.add_argument("--output", type=Path,
                       help="New SVG source map, with the world and geology to build beside it. "
                            "Omit for a preview.")
    coast.add_argument("--strength", type=float, default=1.0,
                       help="0 keeps the drawing, 1 targets Earth, 2 adds wider funnel bays.")
    coast.add_argument("--no-inlets", action="store_true", help="Keep river mouths unchanged.")
    coast.add_argument("--no-headlands", action="store_true",
                       help="Add no headlands, and no coves between them.")
    coast.add_argument("--no-islands", action="store_true", help="Add no islands.")
    coast.add_argument("--no-ice", action="store_true", help="Ignore former ice cover.")
    coast.set_defaults(_handler=_run_world_coast)
    planet = world_commands.add_parser(
        "planet",
        help="Experimental: whole-planet relief by uplift and erosion, climate and land cover.",
    )
    planet.add_argument("project", type=Path, help="Portable .world.json project.")
    planet.add_argument("--output", type=Path, required=True, help="New build directory.")
    planet.add_argument("--geology", type=Path, help="Optional matching .geology.json recipe.")
    planet.add_argument("--seed", type=int, default=20261006)
    planet.add_argument("--nodes", type=int, default=200_000,
                        help="Sphere mesh nodes (200,000 ~ 50 km spacing on an Earth-size world; "
                             "3,200,000 ~ 12 km resolves Earth-scale ranges and valleys).")
    planet.add_argument("--duration-myr", type=float, default=30.0)
    planet.add_argument("--erodibility", type=float, default=2.9e-6,
                        help="Base erodibility; lower values give higher relief.")
    planet.add_argument("--process-km2", type=float, default=40.0,
                        help="Drainage area added to every node.")
    planet.add_argument("--calibrate", type=int, default=3,
                        help="Geology target corrections (only with --geology).")
    planet.add_argument("--volcanic-islands", action="store_true",
                        help="Let young volcanoes at sea rise as islands (adds land "
                             "beyond your coastline).")
    planet.add_argument("--wonders", type=Path, metavar="FILE",
                        help="Optional matching .wonders.json document of hand-placed wonders.")
    planet.add_argument("--random-wonders", type=wonder_kinds, default=(), metavar="KINDS",
                        help="Fantastical landmarks placed at random: a comma-separated "
                             f"list of {', '.join(WONDER_KINDS)}, or all. Placed wonders "
                             "replace random ones of their kind.")
    planet.add_argument("--wonder-age", type=float, default=0.0, metavar="MYR",
                        help="Age the wonders by eroding each for this many million years "
                             "(0 keeps them fresh; placed wonders may set their own).")
    planet.add_argument("--climate-passes", type=int, default=1,
                        help="Climate/erosion couplings; 0 disables climate and land cover.")
    planet.add_argument("--range-runs", type=int, default=4,
                        help="Extra relief runs calibrating drawn ranges' crests on the final "
                             "mesh (only with ranges in --geology; 0 for a quick draft).")
    planet.add_argument("--relief", choices=("eroded", "stitched"), default="eroded",
                        help="Shapes within the broad heights: from the erosion, or patches of "
                             "Earth's land stitched over them, on regional maps too.")
    planet.add_argument("--width", type=int, default=4096, help="Raster and preview width.")
    planet.add_argument("--maps", default="all", metavar="THEMES",
                        help="Map images to write beside the relief: a comma-separated list "
                             "of theme names as for world view, or all (the default). "
                             "--maps relief is the quick build for iteration: the same "
                             "planet and data files, one picture.")
    planet.add_argument("--river-km2", type=float, default=25_000.0,
                        help="Contributing area for drawn and exported rivers.")
    planet.add_argument("--allow-low-memory", action="store_true",
                        help="Build even when less memory is available than the build is "
                             "expected to need.")
    planet.add_argument("--reuse-ground", action="store_true",
                        help="Start from the ground an earlier build with this option kept "
                             "for the same inputs, settings and pipeline code, and keep "
                             "this build's ground: erosion and climate are not repeated. "
                             "The newest three grounds are kept in your user cache.")
    planet.set_defaults(_handler=_run_world_planet)
    region = world_commands.add_parser(
        "region",
        help="Experimental: finer eroded detail for part of a planet build (cached tiles).",
    )
    region.add_argument("planet", type=Path, help="Planet build folder or its manifest.json.")
    region.add_argument("--lon", type=float, required=True, help="Window centre longitude.")
    region.add_argument("--lat", type=float, required=True, help="Window centre latitude.")
    region.add_argument("--radius-km", type=float, default=500.0)
    region.add_argument("--spacing-km", type=float, default=5.0,
                        help="Level-1 node spacing.")
    region.add_argument("--level", type=int, default=1, choices=(1, 2, 3),
                        help="Detail level: 1 region (5 km), 2 province (1 km), 3 local (200 m); "
                             "each is enriched from the level above, or read from Earth at "
                             "levels 1 and 2 of a stitched planet.")
    region.add_argument("--output", type=Path, required=True, help="New region folder.")
    region.add_argument("--cache", type=Path, help="Tile cache (default: beside the planet).")
    region.add_argument("--pixels", type=int, default=1024)
    region.add_argument("--workers", type=int, default=0, help="Tile processes (0 = auto).")
    region.add_argument("--mask", type=Path,
                        help="A player export (or its map/known.npz): draw only the land the "
                             "party knows at the window's level.")
    region.add_argument("--allow-low-memory", action="store_true",
                        help="Build even when less memory is available than the build is "
                             "expected to need.")
    region.set_defaults(_handler=_run_world_region)
    view = world_commands.add_parser(
        "view", help="Show a saved planet build's map as a globe, polar or flat view."
    )
    _view_arguments(view, ("globe", "north-polar", "south-polar", "equirectangular"), 1600)
    view.add_argument("--output", type=Path, required=True, help="New .png file.")
    view.add_argument("--mask", type=Path,
                      help="A player export (or its map/known.npz): paint the land the party "
                           "does not know with the unknown overlay.")
    view.set_defaults(_handler=_run_world_view)
    spin = world_commands.add_parser(
        "spin", help="Save a saved planet build's globe or polar view turning once, as an "
                     "animated WebP image."
    )
    _view_arguments(spin, ("globe", "north-polar", "south-polar"), 720)
    spin.add_argument("--frames", type=int, default=120, help="Frames in one turn (8-720).")
    spin.add_argument("--seconds", type=float, default=6.0,
                      help="Seconds one turn takes (1-120).")
    spin.add_argument("--output", type=Path, required=True, help="New .webp file.")
    spin.set_defaults(_handler=_run_world_spin)
    globe = world_commands.add_parser(
        "globe", help="Write a saved planet build's map as a 3D globe model (.glb)."
    )
    globe.add_argument("planet", type=Path, help="Planet build folder or its manifest.json.")
    globe.add_argument("--theme", default="atlas",
                       help="Map theme, a build image's name without .png (see world view).")
    globe.add_argument("--output", type=Path, required=True, help="New .glb file.")
    globe.set_defaults(_handler=_run_world_globe)
    features = world_commands.add_parser(
        "features",
        help="Find a planet build's natural features (seas, bays, islands, ranges, peaks, "
             "passes, landforms, forests, deserts, ice, lakes) beside it.",
    )
    features.add_argument("planet", type=Path, help="Planet build folder or its manifest.json.")
    features.add_argument("--output", type=Path,
                          help="New features folder (default: <build>.features beside it).")
    features.set_defaults(_handler=_run_world_features)
    history = commands.add_parser(
        "history",
        help="Generate a world's history on a planet build.",
        description="Generate the history of a world's peoples, kingdoms and persons on a "
                    "planet build, as a scenario build beside it.",
    )
    history.set_defaults(_command_parser=history)
    history_commands = history.add_subparsers(dest="history_command", title="history commands")
    people = history_commands.add_parser(
        "people", help="List the residents of a town in a year of a history build.")
    people.add_argument("build", type=Path, help="History build folder or its manifest.json.")
    people.add_argument("town", help="The town's identity, such as town-7k2m9qx4hd3f.")
    people.add_argument("year", type=int, help="The year, in the standard calendar.")
    people.add_argument("--count", type=int,
                        help="List the first residents, as many as this many people hold "
                             "(at most the town's size).")
    people.set_defaults(_handler=_run_history_people)
    new = history_commands.add_parser(
        "new", help="Start a scenario that names a planet build; every other key is a default.")
    new.add_argument("world", type=Path, help="Planet build folder or its manifest.json.")
    new.add_argument("--output", type=Path,
                     help="New .scenario.json file (default: beside the build, named after it).")
    new.set_defaults(_handler=_run_history_new)
    build = history_commands.add_parser(
        "build", help="Build the history of a scenario, century by century, into a new folder.")
    build.add_argument("scenario", type=Path, help="A .scenario.json file.")
    build.add_argument("--output", type=Path, required=True, help="New history build folder.")
    build.add_argument("--until", type=int, metavar="YEAR",
                       help="The last century to build, from the scenario's first to its last "
                            "(default: its last).")
    build.set_defaults(_handler=_run_history_build)
    names = history_commands.add_parser(
        "names", help="Print sample names per people and kind, to judge the sound sets.")
    names.add_argument("scenario", type=Path, help="A .scenario.json file.")
    names.add_argument("--sample", type=int, default=40,
                       help="Names per people and kind (1-1000).")
    names.set_defaults(_handler=_run_history_names)
    pages = history_commands.add_parser(
        "pages", help="Write the Markdown pages of a history build under pages/ in it; only "
                      "pages whose text changed are written again.")
    pages.add_argument("build", type=Path, help="History build folder or its manifest.json, or a "
                                                "campaign folder.")
    pages.add_argument("--least-importance", type=float, default=0.0,
                       help="Leave events below this importance (0-1) out of timelines.")
    pages.add_argument("--output", type=Path,
                       help="Folder of the pages: new, empty or one of pages (default: "
                            "pages/ in the build or campaign).")
    pages.add_argument("--only", action="append", default=[], metavar="KIND|ID",
                       help="Write only the pages of this kind (an entity kind, an event kind "
                            "or 'event') or of this row; repeat for more. No indexes.")
    pages.add_argument("--near", metavar="LON,LAT,KM|ID,KM",
                       help="Write only the pages of rows within KM of a place or of a row's "
                            "place (with --only: of those rows). No indexes.")
    pages.set_defaults(_handler=_run_history_pages)
    find = history_commands.add_parser(
        "find", help="Find things, events and facts in a history build by words, kind, time, "
                     "place or link; the search index is written first when needed.")
    find.add_argument("build", type=Path, help="History build folder or its manifest.json, or a "
                                               "campaign folder.")
    find.add_argument("words", nargs="?", default="",
                      help="Words a name or text must hold, each as the start of a word.")
    find.add_argument("--kind", help="An entity kind, an event kind, or 'event' for every event.")
    find.add_argument("--from", dest="since", type=int, help="Rows that last into this year "
                                                             "or later.")
    find.add_argument("--until", type=int, help="Rows that began by this year.")
    find.add_argument("--near", help="Rows within KM of a place: lon,lat,km.")
    find.add_argument("--linked", help="Rows linked to this identity, either way.")
    find.add_argument("--at", type=int,
                      help="The facts that held at any time in this year, instead of rows; "
                           "the other options choose their subject.")
    find.set_defaults(_handler=_run_history_find)
    diff = history_commands.add_parser(
        "diff", help="Tell what changed from one history build to another of the same planet: "
                     "scenario entries, rows by century and kind, and by distance.")
    diff.add_argument("first", metavar="A", type=Path,
                      help="History build folder or its manifest.json.")
    diff.add_argument("second", metavar="B", type=Path, help="The build to compare with it.")
    diff.add_argument("--near", metavar="LON,LAT,KM|ID,KM",
                      help="Keep the rows within KM of a place or of a row's place and measure "
                           "from there (default: from the differing entries' places).")
    diff.add_argument("--from", dest="since", type=int, help="Centuries holding this year or "
                                                             "later ones.")
    diff.add_argument("--until", type=int, help="Centuries holding this year or earlier ones.")
    diff.add_argument("--output", type=Path,
                      help="New file for the differing rows as JSON Lines.")
    diff.set_defaults(_handler=_run_history_diff)
    export = history_commands.add_parser(
        "export", help="Write the player version of a history build: what the people of home "
                       "towns know at a date, under opaque keys, into a new folder.")
    export.add_argument("build", type=Path, help="History build folder or its manifest.json.")
    _observer_arguments(export)
    export.add_argument("--output", type=Path, required=True,
                        help="New folder of the player version, such as party.player.")
    export.add_argument("--secret",
                        help="The secret of the opaque keys, in hexadecimal (at least 32 digits); "
                             "without it the one kept with the build for an export of this "
                             "folder name, drawn at random the first time.")
    export.add_argument("--people", help="The party's people, in place of each home's.")
    export.add_argument("--faith", help="The party's faith, in place of each home's.")
    export.add_argument("--kingdom", help="The party's kingdom, in place of each home's.")
    export.add_argument("--order", action="append", default=[],
                        help="An order the party belongs to; repeat for several.")
    export.set_defaults(_handler=_run_history_export)
    know = history_commands.add_parser(
        "know", help="Print what the people of home towns know of a row at a date, with each "
                     "term of its score.")
    know.add_argument("build", type=Path, help="History build folder or its manifest.json, or a "
                                               "campaign folder, whose homes and date count.")
    know.add_argument("row", help="The row's identity, such as kingdom-2c9v5m1x8qpa.")
    _observer_arguments(know, required=False)
    know.set_defaults(_handler=_run_history_know)
    cards = history_commands.add_parser(
        "cards", help="Print the local events that cards offer about a place on a day, or how "
                      "one card fits the world.")
    cards.add_argument("source", type=Path, metavar="SOURCE",
                       help="Campaign folder, or a history build with --near and --date.")
    cards.add_argument("--near", metavar="TOWN,KM|LON,LAT,KM",
                       help="A town or a position, and how far about it (default: the "
                            "campaign's place, 30 km).")
    cards.add_argument("--date", metavar="YEAR/DAY",
                       help="The day (default: the campaign's present).")
    cards.add_argument("--card", metavar="ID",
                       help="How many towns this card fits, and the twenty nearest that have it "
                            "on that day, the first in full.")
    cards.add_argument("--cards", type=Path, metavar="DIR",
                       help="Folder of .toml files of your own cards, read beside the tool's "
                            "(default: those of the campaign).")
    cards.set_defaults(_handler=_run_history_cards)
    _campaign_commands(history_commands.add_parser(
        "campaign", help="Play a campaign on a history build: its date, the party's place and "
                         "the page of the world now."))
    return parser


def _campaign_commands(campaign: argparse.ArgumentParser) -> None:
    campaign.set_defaults(_command_parser=campaign)
    commands = campaign.add_subparsers(dest="campaign_command", title="campaign commands")
    new = commands.add_parser(
        "new", help="Begin a campaign in a new folder; the build is never changed.")
    new.add_argument("build", type=Path, help="History build folder or its manifest.json.")
    new.add_argument("--output", type=Path, required=True,
                     help="New campaign folder, such as saturday.campaign.")
    new.add_argument("--date", required=True,
                     help="The first day, YEAR/DAY in the standard calendar.")
    new.add_argument("--place", metavar="TOWN", help="The town the party is in.")
    _position_arguments(new)
    new.add_argument("--home", action="append", default=[], metavar="TOWN",
                     help="A home town of the party (default: the town of --place); repeat "
                          "for several.")
    new.add_argument("--people", help="The party's people, in place of each home's.")
    new.add_argument("--faith", help="The party's faith, in place of each home's.")
    new.add_argument("--kingdom", help="The party's kingdom, in place of each home's.")
    new.add_argument("--order", action="append", default=[],
                     help="An order the party belongs to; repeat for several.")
    new.add_argument("--secret",
                     help="The secret of the players' opaque keys, in hexadecimal (at least 32 "
                          "digits; default: drawn at random).")
    new.set_defaults(_handler=_run_campaign_new)
    place = commands.add_parser("place", help="Say where the party is now.")
    place.add_argument("campaign", type=Path, help="Campaign folder.")
    place.add_argument("town", nargs="?", help="The town's identity.")
    _position_arguments(place)
    place.add_argument("--left", metavar="YEAR/DAY",
                       help="The day the party set out for it (default: today).")
    place.set_defaults(_handler=_run_campaign_place)
    advance = commands.add_parser("advance", help="Move the date forward and list what passed.")
    advance.add_argument("campaign", type=Path, help="Campaign folder.")
    advance.add_argument("to", metavar="YEAR/DAY|+DAYS", help="The new date, or the days that "
                                                               "pass, such as +21.")
    advance.set_defaults(_handler=_run_campaign_advance)
    forecast = commands.add_parser(
        "forecast", help="List what is to come, by date, or change an event of it.")
    forecast.add_argument("campaign", type=Path, help="Campaign folder.")
    forecast.add_argument("--until", metavar="YEAR/DAY",
                          help="The last day listed (default: a year ahead).")
    forecast.add_argument("--km", type=float, help="Only events within this distance of the "
                                                   "party.")
    change = forecast.add_mutually_exclusive_group()
    change.add_argument("--shift", nargs=2, metavar=("EVENT", "YEAR/DAY|+DAYS|-DAYS"),
                        help="Move an event to come to another day, with what belongs to it.")
    change.add_argument("--cancel", metavar="EVENT",
                        help="Leave an event to come out, with what goes with it.")
    change.add_argument("--restore", metavar="EVENT",
                        help="Put a shifted or cancelled event back where the build has it.")
    forecast.set_defaults(_handler=_run_campaign_forecast)
    cards = commands.add_parser(
        "cards", help="List the local events about the party and what is kept of them, or pin, "
                      "dismiss or play one.")
    cards.add_argument("campaign", type=Path, help="Campaign folder.")
    keep = cards.add_mutually_exclusive_group()
    keep.add_argument("--pin", metavar="ID",
                      help="Keep an offer with its words and days, or offer a card that fits.")
    keep.add_argument("--dismiss", metavar="ID", help="Leave an offer out.")
    keep.add_argument("--played", metavar="ID",
                      help="Keep an offer as played; the card is not offered again for ten "
                           "years.")
    keep.add_argument("--drop", metavar="ID", help="Forget what is kept of a card.")
    where = cards.add_mutually_exclusive_group()
    where.add_argument("--at", metavar="TOWN", help="The town (default: the party's).")
    where.add_argument("--anywhere", action="store_true",
                       help="No town: a card pinned so waits for the first town the party "
                            "reaches that it fits, one dismissed so is offered no more.")
    cards.add_argument("--force", action="store_true",
                       help="Pin a card where it does not fit.")
    cards.add_argument("--end", type=int, metavar="N",
                       help="With --played: the number of the end that came about.")
    cards.add_argument("--note", metavar="TEXT", help="With --played: what you want to keep.")
    cards.set_defaults(_handler=_run_campaign_cards)
    journal = commands.add_parser(
        "journal", help="Read journal.toml, in which you write what the party was told: what each "
                        "entry was taken for, and where the party was.")
    journal.add_argument("campaign", type=Path, help="Campaign folder.")
    journal.set_defaults(_handler=_run_campaign_journal)
    export = commands.add_parser(
        "export", help="Write the player version at the present: what the party knows from its "
                       "homes, into a new folder.")
    export.add_argument("campaign", type=Path, help="Campaign folder.")
    export.add_argument("--output", type=Path, required=True,
                        help="New folder of the player version, such as party.player.")
    export.add_argument("--preview", action="store_true",
                        help="Only look: do not count it as given to the players, and write "
                             "nothing into the campaign.")
    export.set_defaults(_handler=_run_campaign_export)


def _position_arguments(command: argparse.ArgumentParser) -> None:
    command.add_argument("--lon", type=float, help="A position instead of a town: longitude.")
    command.add_argument("--lat", type=float, help="A position instead of a town: latitude.")


def _print_kept(written: Written) -> None:
    """What a command keeps anew of local events, and where the page of the world now lies."""
    for line in written.kept:
        print(line)
    print(f"The world now: {written.path}")


def _run_campaign_new(arguments: argparse.Namespace) -> int:
    from map_maker.history.application.campaign import new_campaign, party_place

    try:
        written = new_campaign(
            arguments.build, arguments.output, arguments.date,
            party_place(arguments.place, arguments.lon, arguments.lat), homes=arguments.home,
            people=arguments.people, faith=arguments.faith, kingdom=arguments.kingdom,
            orders=arguments.order, secret=arguments.secret)
    except (OSError, ValueError) as error:
        print(f"Campaign not begun: {error}", file=sys.stderr)
        return 1
    print(f"Campaign begun: {arguments.output}")
    print(f"{written.page.title}. {written.page.here}")
    short = ", less than a century" if written.years_left < 100 else ""
    print(f"The build runs on for {written.years_left} years{short}.")
    print(f"The world now: {written.path}")
    return 0


def _run_campaign_place(arguments: argparse.Namespace) -> int:
    from map_maker.history.application.campaign import move_party, party_place

    try:
        written, lines = move_party(
            arguments.campaign, party_place(arguments.town, arguments.lon, arguments.lat),
            arguments.left)
    except (OSError, ValueError) as error:
        print(f"The party was not moved: {error}", file=sys.stderr)
        return 1
    print(f"{written.page.title}. {written.page.here}")
    for line in lines:
        print(line)
    _print_kept(written)
    return 0


def _run_campaign_advance(arguments: argparse.Namespace) -> int:
    from map_maker.history.application.campaign import advance

    try:
        written, lines = advance(arguments.campaign, arguments.to)
    except (OSError, ValueError) as error:
        print(f"The date was not moved: {error}", file=sys.stderr)
        return 1
    print("\n".join(lines))
    _print_kept(written)
    return 0


def _run_campaign_forecast(arguments: argparse.Namespace) -> int:
    from map_maker.history.application.campaign import (
        cancel_event,
        look_ahead,
        restore_event,
        shift_event,
    )

    if (arguments.shift, arguments.cancel, arguments.restore) != (None, None, None):
        try:
            if (arguments.until, arguments.km) != (None, None):
                raise ValueError("--until and --km belong to the list; give them without a change.")
            written, lines = (
                shift_event(arguments.campaign, *arguments.shift) if arguments.shift
                else cancel_event(arguments.campaign, arguments.cancel) if arguments.cancel
                else restore_event(arguments.campaign, arguments.restore))
        except (OSError, ValueError) as error:
            print(f"The forecast was not changed: {error}", file=sys.stderr)
            return 1
        print("\n".join(lines))
        _print_kept(written)
        return 0
    try:
        lines = look_ahead(arguments.campaign, arguments.until, arguments.km)
    except (OSError, ValueError) as error:
        print(f"No forecast: {error}", file=sys.stderr)
        return 1
    print("\n".join(lines))
    return 0


def _run_campaign_cards(arguments: argparse.Namespace) -> int:
    from map_maker.history.adapters.card_pages import event_lines, kept_line
    from map_maker.history.application.campaign import drop_card, keep_card
    from map_maker.history.application.cards import open_kept
    from map_maker.history.pipeline.kept_cards import State

    given = {name for name in ("pin", "dismiss", "played", "drop", "at", "anywhere", "force",
                               "end", "note") if getattr(arguments, name) not in (None, False)}
    takes = {"pin": {"at", "anywhere", "force"}, "dismiss": {"at", "anywhere"},
             "played": {"at", "end", "note"}, "drop": {"at", "anywhere"}}
    action = next(iter(given & set(takes)), None)
    try:
        if wrong := sorted(given - {action} - (set[str]() if action is None else takes[action])):
            raise ValueError(f"--{wrong[0]} goes with " + " or ".join(
                f"--{name}" for name in takes if wrong[0] in takes[name]) + " alone.")
        if arguments.force and arguments.anywhere:
            raise ValueError("--force pins a card in one town, --anywhere lets it wait for one "
                             "it fits.")
        if action is None:
            opened = open_kept(arguments.campaign)
            events, world = opened.events(), opened.local.world
            print("\n".join((f"# {events.title}", "", *event_lines(events, whole=True))))
            if opened.kept:
                print("\n**Kept**\n")
            for line in opened.kept:
                print(f"- {kept_line(line, world.name, world.present)}")
            return 0
        card = getattr(arguments, action)
        if action == "drop":
            written, line = drop_card(arguments.campaign, card, town=arguments.at,
                                      anywhere=arguments.anywhere)
            print(f"Dropped: {line}")
        else:
            state = {"pin": State.PINNED, "dismiss": State.DISMISSED, "played": State.PLAYED}
            written = keep_card(arguments.campaign, state[action], card, town=arguments.at,
                                anywhere=arguments.anywhere, force=arguments.force,
                                end=arguments.end, note=arguments.note)
    except (OSError, ValueError) as error:
        print(f"No card was kept: {error}" if action else f"No local events: {error}",
              file=sys.stderr)
        return 1
    _print_kept(written)
    return 0


def _observer_arguments(command: argparse.ArgumentParser, *, required: bool = True) -> None:
    """The homes and date of an observer, shared by ``history export`` and ``know``."""
    command.add_argument("--home", action="append", required=required, default=[],
                         help="A home town's identity, such as town-7k2m9qx4hd3f; repeat for "
                              "a party from several towns.")
    command.add_argument("--date", required=required,
                         help="The date, YEAR or YEAR/DAY in the standard calendar.")


def _run_history_export(arguments: argparse.Namespace) -> int:
    from map_maker.history.application.knowledge import export_player

    return _export(arguments.output, lambda output: export_player(
        arguments.build, arguments.home, arguments.date, output, secret=arguments.secret,
        people=arguments.people, faith=arguments.faith, kingdom=arguments.kingdom,
        orders=arguments.order))


def _run_campaign_journal(arguments: argparse.Namespace) -> int:
    from map_maker.history.application.journal import journal_lines, read_entries

    try:
        read = read_entries(arguments.campaign)
    except (OSError, ValueError) as error:
        print(f"No journal: {error}", file=sys.stderr)
        return 1
    print("\n".join(journal_lines(read)))
    return 0


def _run_campaign_export(arguments: argparse.Namespace) -> int:
    from map_maker.history.application.knowledge import export_campaign

    return _export(arguments.output, lambda output: export_campaign(
        arguments.campaign, output, preview=arguments.preview))


def _export(output: Path, make: Callable[[Path], Exported]) -> int:
    """Write a player export and say what it holds."""
    from map_maker.history.adapters.player_export import MANIFEST
    from map_maker.history.domain.text import short_date

    there = output.exists()  # a folder this run did not make is not its to talk of
    try:
        found = make(output)
    except (OSError, ValueError) as error:
        print(f"Player export failed: {error}", file=sys.stderr)
        if not there and output.is_dir() and not (output / MANIFEST).exists():
            print(f"{output} has no manifest, so it is not a player export and may be deleted.",
                  file=sys.stderr)
        return 1
    print(f"Player export complete: {found.folder} ({found.rows:,} rows, {found.facts:,} facts, "
          f"{found.pages:,} pages); the leak check passed.")
    if found.accounts[0]:
        accounts, things = found.accounts
        print(f"It holds {accounts:,} account{'s' * (accounts != 1)} of {things:,} "
              f"thing{'s' * (things != 1)} the party was told of or saw.")
    if found.kept:
        print(f"Of {found.kept:,} thing{'s' * (found.kept != 1)} it keeps what the players knew "
              "before and the people at home tell no more.")
    if found.news is not None:
        since = short_date(found.news.since)
        print(f"New to the players since {since}: {', '.join(found.news.kinds) or 'nothing'}.")
        if found.news.greatest:
            print(f"The greatest of it: {', '.join(found.news.greatest)}.")
    if found.note is not None:
        print(found.note)
    if found.secret_file is not None and found.secret_reused:
        print(f"Its keys are those of the earlier export of this name: the secret kept in "
              f"{found.secret_file}.")
    elif found.secret_file is not None:
        print(f"The secret of its keys is kept with the build in {found.secret_file}; an "
              "export of the same folder name uses it again. Never hand it to the players.")
    return 0


def _run_history_know(arguments: argparse.Namespace) -> int:
    from map_maker.history.application.journal import telling_words
    from map_maker.history.application.knowledge import know
    from map_maker.history.domain.knowledge import Level

    try:
        found = know(arguments.build, arguments.home, arguments.date, arguments.row)
    except (OSError, ValueError, KeyError) as error:
        message = error.args[0] if isinstance(error, KeyError) and error.args else error
        print(f"Knowledge not worked out: {message}", file=sys.stderr)
        return 1
    if found.note is not None:
        print(found.note)
    print(f"{found.id}: {found.level.word} (score {found.score:.2f})")
    count = "at its greatest" if found.greatest else "as it is now"
    print(f"  importance {found.importance:.3f}, {count}")
    joined = "; no road joins it to a home, so at most a rumour" if found.unjoined else ""
    print(f"  hours {found.hours:,.0f} from {found.home}{joined}")
    print(f"  age {found.age:,.0f} years")
    print(f"  bonds {found.bonds:.0f} (2 count at most)")
    cap = "" if found.cap is Level.DETAILED else f"; it allows {found.cap.word} at most"
    print(f"  secrecy {found.secrecy:.2f}{cap}")
    if found.forced:
        print("  common knowledge of the home: its town, its facts, its kingdom, house and capital")
    for telling in found.told:
        print(f"  {telling_words(telling)}")
    return 0


def _run_history_people(arguments: argparse.Namespace) -> int:
    from map_maker.history.application.people import town_list
    from map_maker.history.domain.ids import Identity

    try:
        if arguments.count is not None and arguments.count < 0:
            raise ValueError(f"A count must not be negative, not {arguments.count}.")
        found = town_list(arguments.build, Identity.parse(arguments.town), arguments.year,
                          arguments.count)
    except (OSError, ValueError) as error:
        print(f"No residents: {error}", file=sys.stderr)
        return 1
    for person in found.persons:
        print("\t".join((str(person.id), str(person.people), person.sex,
                         str(found.year - person.born), str(person.family), person.trade)))
    print(f"{len(found.persons)} residents of {found.town} in {found.year}; its size "
          f"{found.size:,.0f}.")
    return 0


def _run_history_cards(arguments: argparse.Namespace) -> int:
    from map_maker.history.adapters.card_pages import card_lines, event_lines
    from map_maker.history.application.cards import open_local

    try:
        opened = open_local(arguments.source, near=arguments.near, date=arguments.date,
                            cards=arguments.cards, world=arguments.card is not None)
        if arguments.card is not None:
            lines = card_lines(opened.local.card(arguments.card))
        else:
            events = opened.events()
            lines = [f"# {events.title}", "", *([events.about, ""] if events.about else []),
                     *event_lines(events, whole=True)]
    except (OSError, ValueError) as error:
        print(f"No local events: {error}", file=sys.stderr)
        return 1
    print("\n".join(lines))
    return 0


def _run_history_new(arguments: argparse.Namespace) -> int:
    from map_maker.history.application.scenario import new_scenario

    try:
        path = new_scenario(arguments.world, arguments.output)
    except (OSError, ValueError) as error:
        print(f"Scenario not written: {error}", file=sys.stderr)
        return 1
    print(f"Scenario written: {path}")
    return 0


def _run_history_build(arguments: argparse.Namespace) -> int:
    from map_maker.history.adapters.build_files import MANIFEST
    from map_maker.history.application.build import build_history
    from map_maker.history.application.fates import summary

    def progress(fraction: float, message: str) -> None:
        print(f"{int(fraction * 100):3d}% {message}", file=sys.stderr, flush=True)

    output: Path = arguments.output
    existed = output.exists()  # never called deletable when it was there before
    try:
        path = build_history(arguments.scenario, output, until=arguments.until,
                             progress=progress)
    except KeyboardInterrupt:
        if existed or not output.is_dir():
            print("History build stopped before it wrote anything.", file=sys.stderr)
        elif (output / MANIFEST).exists():
            print(f"History build stopped after it was complete: {output}", file=sys.stderr)
        else:
            print(f"History build stopped: {output} has no manifest, so it is not a build and "
                  "may be deleted.", file=sys.stderr)
        return 130
    except (OSError, ValueError) as error:
        print(f"History build failed: {error}", file=sys.stderr)
        return 1
    print(f"History build complete: {path}")
    for line in summary(path):
        print(line)
    return 0


def _run_history_names(arguments: argparse.Namespace) -> int:
    import textwrap

    from map_maker.history.application.names import name_samples

    try:
        samples = name_samples(arguments.scenario, arguments.sample)
    except (OSError, ValueError) as error:
        print(f"No names: {error}", file=sys.stderr)
        return 1
    for found in samples:
        whose = f"{found.people}: {found.sounds}" if found.people else f"{found.sounds} (no people)"
        print(whose)
        for label, names in found.names:
            joined = ", ".join(name.replace(" ", "\u00a0") for name in names)  # whole names
            print(textwrap.fill(joined, width=100, initial_indent=f"  {label}: ",
                                subsequent_indent="    ", break_long_words=False)
                  .replace("\u00a0", " "))
    return 0


def _run_history_pages(arguments: argparse.Namespace) -> int:
    from map_maker.history.application.pages import write_build_pages

    def progress(fraction: float, message: str) -> None:
        print(f"{int(fraction * 100):3d}% {message}", file=sys.stderr, flush=True)

    try:
        written = write_build_pages(arguments.build,
                                    least_importance=arguments.least_importance,
                                    output=arguments.output, only=arguments.only,
                                    near=arguments.near, progress=progress)
    except (OSError, ValueError) as error:
        print(f"Pages not written: {error}", file=sys.stderr)
        return 1
    for identity in written.unused_texts:
        print(f"The scenario's text for {identity} names no row of the build.", file=sys.stderr)
    print(f"Pages written: {written.folder} ({written.files:,} files written, "
          f"{written.unchanged:,} unchanged, {written.removed:,} removed)")
    return 0


def _run_history_find(arguments: argparse.Namespace) -> int:
    from map_maker.history.application.find import fact_line, find, parse_near, row_line
    from map_maker.history.domain.ids import Identity

    try:
        found = find(arguments.build, arguments.words, kind=arguments.kind,
                     since=arguments.since, until=arguments.until,
                     near=None if arguments.near is None else parse_near(arguments.near),
                     linked=None if arguments.linked is None else Identity.parse(arguments.linked),
                     at=arguments.at)
    except (OSError, ValueError) as error:
        print(f"Search failed: {error}", file=sys.stderr)
        return 1
    if found.written:
        print(f"Search index written: {found.index}", file=sys.stderr)
    for hit in found.rows:
        print(row_line(hit))
    for held in found.facts:
        print(fact_line(held))
    print(f"{len(found.rows) + len(found.facts):,} found.")
    return 0


def _run_history_diff(arguments: argparse.Namespace) -> int:
    from map_maker.history.application.diff import diff

    try:
        written = diff(arguments.first, arguments.second, print, near=arguments.near,
                        since=arguments.since, until=arguments.until, output=arguments.output)
    except (OSError, ValueError) as error:
        print(f"Comparison failed: {error}", file=sys.stderr)
        return 1
    for index in written:
        print(f"Search index written: {index}", file=sys.stderr)
    return 0


def _run_world_planet(arguments: argparse.Namespace) -> int:
    from map_maker.terrain.application.build_memory import NotEnoughMemory
    from map_maker.terrain.application.planet import build_planet, user_ground_cache
    from map_maker.terrain.application.structure_report import report_messages, structure_report
    from map_maker.terrain.domain.planet import PlanetSettings
    from map_maker.terrain.domain.wonders import WonderSettings

    last = [-1]

    def progress(fraction: float, message: str) -> None:
        percent = int(fraction * 100)
        if percent != last[0]:
            last[0] = percent
            print(f"{percent:3d}% {message}", file=sys.stderr, flush=True)

    try:
        settings = PlanetSettings(
            seed=arguments.seed,
            nodes=arguments.nodes,
            duration_myr=arguments.duration_myr,
            erodibility=arguments.erodibility,
            process_area_km2=arguments.process_km2,
            calibration_iterations=arguments.calibrate,
            climate_passes=arguments.climate_passes,
            range_calibration_runs=arguments.range_runs,
            volcanic_islands=arguments.volcanic_islands,
            relief=arguments.relief,
        )
        path = build_planet(
            arguments.project, arguments.output, arguments.geology, settings,
            wonders_path=arguments.wonders,
            wonder_settings=WonderSettings(arguments.random_wonders, arguments.wonder_age),
            width=arguments.width, river_km2=arguments.river_km2, progress=progress,
            maps=None if arguments.maps.strip().lower() == "all" else tuple(
                name.strip().lower() for name in arguments.maps.split(",") if name.strip()
            ),
            low_memory_ok=arguments.allow_low_memory,
            ground_cache=user_ground_cache() if arguments.reuse_ground else None,
        )
    except NotEnoughMemory as error:
        print(f"Planet generation not started: {error}", file=sys.stderr)
        print("Add --allow-low-memory to build anyway.", file=sys.stderr)
        return 1
    except (OSError, ValueError, RuntimeError) as error:
        print(f"Planet generation failed: {error}", file=sys.stderr)
        return 1
    print(f"Planet build complete: {path}")
    manifest = json.loads(path.read_text(encoding="utf-8"))
    print("Experimental relief and provisional climate; see relief.png"
          + (" / atlas.png." if "atlas.png" in manifest["outputs"] else "."))
    lines = structure_report(manifest["metrics"])
    for message in report_messages(lines):
        print(message)
    for line in lines:
        if line.warning is not None:
            print(line.warning)
    return 0


def _run_world_region(arguments: argparse.Namespace) -> int:
    from map_maker.terrain.adapters.known_mask import read_mask
    from map_maker.terrain.application.build_memory import NotEnoughMemory
    from map_maker.terrain.application.planet_region import build_region
    from map_maker.terrain.domain.planet import RegionalSettings

    def progress(fraction: float, message: str) -> None:
        print(f"{int(fraction * 100):3d}% {message}", file=sys.stderr, flush=True)

    try:
        spacing = arguments.spacing_km
        settings = RegionalSettings(spacing_km=spacing, process_area_km2=24 * spacing * spacing)
        path = build_region(
            arguments.planet, arguments.output, (arguments.lon, arguments.lat),
            arguments.radius_km, settings, level=arguments.level, cache=arguments.cache,
            pixels=arguments.pixels,
            workers=arguments.workers or None, progress=progress,
            mask=None if arguments.mask is None else read_mask(arguments.mask),
            low_memory_ok=arguments.allow_low_memory,
        )
    except NotEnoughMemory as error:
        print(f"Region generation not started: {error}", file=sys.stderr)
        print("Add --allow-low-memory to build anyway.", file=sys.stderr)
        return 1
    except (OSError, ValueError, RuntimeError) as error:
        print(f"Region generation failed: {error}", file=sys.stderr)
        return 1
    print(f"Region complete: {path}")
    print("Experimental detail; tiles are cached and reused by later regions.")
    return 0


def _view_arguments(
    command: argparse.ArgumentParser, projections: tuple[str, ...], pixels: int
) -> None:
    """The build, map and view options shared by ``world view`` and ``world spin``."""
    command.add_argument("planet", type=Path, help="Planet build folder or its manifest.json.")
    command.add_argument("--theme", default="atlas",
                         help="Map theme, a build image's name without .png: atlas, relief, "
                              "topographic, parchment, koppen, volcanoes, precipitation, "
                              "temperature, plates, seafloor, basins, geology.")
    command.add_argument("--projection", default="globe", choices=projections)
    command.add_argument("--lon", type=float, default=0.0,
                         help="Globe centre, or the meridian at the bottom/top of a polar "
                              "view (where a spin starts).")
    command.add_argument("--lat", type=float, default=0.0, help="Globe centre latitude.")
    command.add_argument("--zoom", type=float, default=1.0,
                         help="Globe zoom: 1 shows the whole globe, up to 16.")
    command.add_argument("--limit", type=float, default=0.0,
                         help="Latitude at the edge of a polar view (0 = the equator).")
    command.add_argument("--pixels", type=int, default=pixels, help="Height in pixels.")
    command.add_argument("--width", type=int, default=None,
                         help="Width in pixels (default: square, or twice the height for a "
                              "flat world). Globe and polar views fit the shorter side.")
    command.add_argument("--graticule", action="store_true", help="Draw a 30-degree grid.")


def _run_world_view(arguments: argparse.Namespace) -> int:
    from map_maker.terrain.adapters.known_mask import read_mask
    from map_maker.terrain.adapters.map_projection import MapProjection
    from map_maker.terrain.application.planet_views import export_view

    try:
        projection = MapProjection(
            arguments.projection, arguments.lon, arguments.lat, arguments.limit, arguments.zoom
        )
        path = export_view(
            arguments.planet, arguments.output, arguments.theme, projection,
            arguments.pixels, width=arguments.width, graticule=arguments.graticule,
            mask=None if arguments.mask is None else read_mask(arguments.mask),
        )
    except (OSError, ValueError) as error:
        print(f"View failed: {error}", file=sys.stderr)
        return 1
    print(f"View written: {path}")
    return 0


def _run_world_spin(arguments: argparse.Namespace) -> int:
    from map_maker.terrain.adapters.map_projection import MapProjection
    from map_maker.terrain.application.planet_views import export_spin

    try:
        projection = MapProjection(
            arguments.projection, arguments.lon, arguments.lat, arguments.limit, arguments.zoom
        )
        path = export_spin(
            arguments.planet, arguments.output, arguments.theme, projection,
            arguments.pixels, width=arguments.width, frames=arguments.frames,
            seconds=arguments.seconds, graticule=arguments.graticule,
        )
    except (OSError, ValueError) as error:
        print(f"Spin failed: {error}", file=sys.stderr)
        return 1
    print(f"Spin written: {path}")
    return 0


def _run_world_globe(arguments: argparse.Namespace) -> int:
    from map_maker.terrain.application.planet_views import export_globe

    try:
        path = export_globe(arguments.planet, arguments.output, arguments.theme)
    except (OSError, ValueError) as error:
        print(f"Globe failed: {error}", file=sys.stderr)
        return 1
    print(f"Globe written: {path}")
    return 0


def _run_world_features(arguments: argparse.Namespace) -> int:
    from map_maker.terrain.application.features import planet_features

    try:
        result = planet_features(arguments.planet, arguments.output)
    except (OSError, ValueError) as error:
        print(f"Features failed: {error}", file=sys.stderr)
        return 1
    counts: dict[str, int] = {}
    for feature in result.features.features:
        counts[feature.family] = counts.get(feature.family, 0) + 1
    print(f"Features {'already found' if result.reused else 'complete'}: {result.folder}")
    print(", ".join(f"{family} {count}" for family, count in counts.items()))
    return 0


def _run_world_geology_inspect(arguments: argparse.Namespace) -> int:
    from map_maker.terrain.application.world_geology import open_geology
    try:
        result = open_geology(arguments.recipe).coverage
    except (OSError, ValueError, RuntimeError) as error:
        print(f"Geology inspection failed: {error}", file=sys.stderr)
        return 1
    print(f"Geology inputs: {result.recipe.world.name}; {len(result.recipe.provinces)} provinces")
    print("Ages: Ma before one common present; simulation span is a separate duration.")
    for region in result.regions:
        p = region.profile
        ages = "; ".join(f"{label} {value:g} Ma" if value is not None else f"{label} unknown"
                        for label, value in (("crust", p.crust_age_ma),
                                             ("rejuvenation", p.rejuvenation_age_ma),
                                             ("simulation span", p.evolution_duration_ma)))
        landform = (
            f"{p.landform.character}; base {p.landform.elevation_m:g} m; "
            f"relief {p.landform.relief_m:g} m" if p.landform else "background terrain"
        )
        print(f"  {region.name}: {region.area_km2:,.0f} km²; {p.setting}; {ages}; {landform}")
    print("Hypotheses and explicit guidance; inspection generates no relief, erosion or climate.")
    print("Use world planet --geology RECIPE to build a planet from these inputs.")
    return 0


def _run_world_context_inspect(arguments: argparse.Namespace) -> int:
    from map_maker.terrain.adapters.build_identity import runtime_identity
    from map_maker.terrain.application.world_context import open_context
    try:
        run = open_context(arguments.context)
    except (OSError, ValueError, RuntimeError) as error:
        print(f"Context inspection failed: {error}", file=sys.stderr)
        return 1
    result = run.context
    rows, columns = result.grid.shape
    print(f"Verified context: {result.world.project.name}; {columns} x {rows} cells")
    print(f"{len(result.water_bodies)} water regions; land {result.land_area_km2:,.0f} km²")
    graph = result.connectivity
    print(f"{len(graph.water_body):,} water pieces; {len(graph.link_nodes):,} shared intervals; "
          f"{graph.component_count} graph components; {graph.split_cells:,} split cells.")
    if graph.fragmented_bodies:
        print(f"Unresolved water regions: {graph.fragmented_bodies}; "
              "no inferred connections; transport unsupported for these regions.")
    print("Shared-edge water openings in km; no depth or transport capacity inferred.")
    print(f"Shore distance: {result.shore_sampling.sample_count:,} samples; "
          f"maximum overestimate {result.shore_sampling.max_error_km:.3f} km.")
    print("Water exposure in 8 look directions; mixed-cell support recorded. Not rainfall.")
    print("Producer matches current runtime." if run.runtime == runtime_identity()
          else "Saved producer differs; viewing is supported, regenerate before exporting.")
    return 0


def _run_world_context(arguments: argparse.Namespace) -> int:
    from map_maker.terrain.application.world_context import build_world_context
    from map_maker.terrain.domain.world_context import WorldContextSettings
    try:
        path = build_world_context(arguments.project, arguments.output,
                                   WorldContextSettings(arguments.latitude_cells))
    except (OSError, ValueError, RuntimeError) as error:
        print(f"World context failed: {error}", file=sys.stderr)
        return 1
    print(f"Geographic context complete: {path}")
    print("Geography, water connectivity, shore distance and exposure; "
          "climate and terrain follow later.")
    return 0


def _run_world_coast(arguments: argparse.Namespace) -> int:
    from map_maker.terrain.application.build_memory import NotEnoughMemory
    from map_maker.terrain.application.coast import CoastSettings, preview_coast, save_coast

    def progress(fraction: float, message: str) -> None:
        print(f"{fraction:4.0%} {message}", file=sys.stderr, flush=True)

    try:
        settings = CoastSettings(
            arguments.strength, not arguments.no_inlets, not arguments.no_islands,
            not arguments.no_ice, not arguments.no_headlands,
        )
        preview = preview_coast(arguments.build, settings, progress)
        print(preview.summary, flush=True)
        if arguments.output is not None:
            _, *inputs = save_coast(preview, arguments.output)
            if inputs:
                print("To adopt this coast, build again with the build's settings:")
                print("map-maker world planet " + " --geology ".join(map(str, inputs))
                      + " --output NEW-BUILD")
    except (OSError, ValueError, KeyError, NotEnoughMemory) as error:
        print(f"Coast step failed: {error}", file=sys.stderr)
        return 1
    return 0


def _run_world_refine_coast(arguments: argparse.Namespace) -> int:
    from map_maker.terrain.application.world import export_refined_coast

    def progress(fraction: float, message: str) -> None:
        print(f"{int(fraction * 100):3d}% {message}", file=sys.stderr, flush=True)

    try:
        coast = export_refined_coast(
            arguments.project, arguments.output, master_seed=arguments.seed,
            detail_km=arguments.detail_km, progress=progress,
        )
    except (OSError, ValueError) as error:
        print(f"Coast export failed: {error}", file=sys.stderr)
        return 1
    islands = sum(1 for s in coast.shapes if s.role == "island")
    print(f"Refined coast written: {arguments.output}")
    print(f"{len(coast.shapes)} shapes ({islands} islands), {coast.points:,} points, "
          f"coast detail down to {coast.detail_km:g} km.")
    print("Import it in the World tab: its coast detail is filled in, so zoomed maps "
          "add only finer detail.")
    return 0


def _run_world_inspect(arguments: argparse.Namespace) -> int:
    from map_maker.terrain.application.world import open_world
    try:
        result = open_world(arguments.project)
    except (OSError, ValueError) as error:
        print(f"World inspection failed: {error}", file=sys.stderr)
        return 1
    print(f"World: {result.project.name}")
    print(f"Spherical Plate Carree, radius {result.project.frame.radius_km:g} km")
    print(f"Continents: {len(result.continents)}; land coverage: {result.land_fraction:.2%}")
    for continent in result.continents:
        print(f"  {continent.name}: {continent.area_km2:,.0f} km²; "
              f"{continent.land_shapes} shapes, {continent.island_shapes} island shapes")
    print(f"Import adjustments: {len(result.adjustments)}; original SVG retained.")
    for adjustment in result.adjustments:
        print(f"  {adjustment.message} ({adjustment.area_source_units2:.6g} square source units)")
    print("Source map ready. Use world planet to build its relief.")
    return 0


def _run_terrain_gui(arguments: argparse.Namespace) -> int:
    from map_maker.history.application.overlays import open_overlays
    from map_maker.terrain.window import run

    run(world=arguments.world, planet=arguments.planet, overlays=open_overlays)
    return 0


def main(argv: Sequence[str] | None = None) -> int:
    parser = create_parser()
    arguments = parser.parse_args(argv)

    handler = getattr(arguments, "_handler", None)
    if handler is not None:
        return handler(arguments)
    command_parser: argparse.ArgumentParser | None = getattr(arguments, "_command_parser", None)
    if command_parser is not None:
        command_parser.print_help()
    else:
        parser.print_help()
    return 0
