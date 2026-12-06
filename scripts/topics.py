"""
Fireside Editorial — topic pool.

Each topic has:
  topic   — the brief sent to the writer model (also stored on the card as "topic")
  keys    — lowercase phrases; if any appears in an existing card's title or slug,
            the topic counts as already covered (catches articles written before
            topics were recorded on cards)
  season  — when the topic may be picked (see SEASONS)

A topic is "used" if its exact text is stored on any card, or any key matches a
card title/slug. When nothing is available the generator exits without writing,
so the pool must be topped up rather than letting the model freewheel into repeats.
"""
import datetime

# (start month, start day, end month, end day), inclusive; may wrap the new year
SEASONS = {
    "christmas": (10, 1, 12, 20),
    "winter": (11, 1, 2, 28),
    "newyear": (12, 26, 1, 31),
}


def in_season(season: str, today: datetime.date) -> bool:
    sm, sd, em, ed = SEASONS[season]
    start, end, cur = (sm, sd), (em, ed), (today.month, today.day)
    if start <= end:
        return start <= cur <= end
    return cur >= start or cur <= end  # window wraps past Dec 31


def T(topic, keys, season):
    return {"topic": topic, "keys": keys, "season": season}


TOPICS = [
    # --- Original pool (all covered as of 2026-12-06; kept so they are never repeated) ---
    T("The art of writing handwritten Christmas cards and letters",
      ["christmas card", "handwritten", "handwriting", "letter writing", "christmas letter"], "christmas"),
    T("How to host a cookie decorating party", ["cookie decorating", "decorating party", "cookie"], "christmas"),
    T("Candle-making for the holiday table", ["candle"], "winter"),
    T("The history of Christmas crackers", ["cracker", "snap of celebration"], "christmas"),
    T("Building a winter reading nook", ["reading nook", "reading corner", "cozy reading"], "winter"),
    T("Traditional mulled wine recipes from around Europe",
      ["mulled", "gluhwein", "glühwein", "glogg", "glögg", "winter in a mug"], "winter"),
    T("The magic of a winter morning walk", ["morning walk", "frost-kissed woods"], "winter"),
    T("Creating an heirloom advent calendar", ["advent"], "christmas"),
    T("How to throw a solstice gathering", ["solstice", "longest night"], "christmas"),
    T("Preserving family recipes for future generations", ["family recipe", "recipes alive", "legacy on every page"], "winter"),
    T("The perfect Christmas movie marathon", ["movie"], "christmas"),
    T("Making your own Christmas potpourri", ["potpourri", "you can smell", "scented journey"], "christmas"),
    T("The tradition of Yule logs and hearth fires", ["yule log", "yule", "hearth fire"], "christmas"),
    T("Winter foraging: pine, rosemary, and juniper", ["forag"], "winter"),
    T("How to start a holiday journaling practice", ["journal"], "winter"),
    T("The joy of secret Santa: a history", ["secret santa", "anonymous gift"], "christmas"),
    T("Handmade gift wrapping techniques", ["wrap"], "christmas"),
    T("Creating a Christmas morning playlist", ["playlist"], "christmas"),
    T("The art of the holiday cheese board", ["cheese"], "christmas"),
    T("Snow globe collecting as a family tradition", ["snow globe"], "christmas"),
    T("Planning a Boxing Day countryside walk", ["boxing day"], "christmas"),

    # --- Gift guides (highest affiliate intent; Christmas window only) ---
    T("Gifts for the home baker: tools and treats that make holiday baking a joy",
      ["home baker", "gifts for the baker"], "christmas"),
    T("Cozy gifts for the reader in your life", ["gifts for readers", "for the reader", "book lover"], "christmas"),
    T("Stocking stuffers with old-fashioned charm", ["stocking stuffer"], "christmas"),
    T("Gifts for the person who has everything: keepsakes and experiences", ["has everything"], "christmas"),
    T("Hostess gifts to bring to a holiday dinner", ["hostess gift", "host gift"], "christmas"),
    T("Handmade gift ideas you can finish in a single evening", ["handmade gift idea", "gifts you can make", "diy gift"], "christmas"),
    T("Gifts for the tea and coffee lover", ["tea lover", "coffee lover"], "christmas"),
    T("Gifts for grandparents that become heirlooms", ["grandparent"], "christmas"),
    T("Cozy gifts: blankets, slippers and the art of staying in", ["slippers", "throw blanket", "cozy gift"], "christmas"),
    T("Thoughtful winter gifts for the gardener", ["gardener"], "christmas"),
    T("Screen-free Christmas gifts children actually play with", ["screen-free", "for kids", "children's gift"], "christmas"),
    T("Teacher gifts that feel personal", ["teacher"], "christmas"),
    T("Gifts for the cook who loves cast iron", ["cast iron"], "christmas"),
    T("Last-minute Christmas gifts that still feel thoughtful", ["last-minute", "last minute"], "christmas"),

    # --- Christmas hosting, decor and traditions ---
    T("Setting a Christmas dinner table: linens, candles and greenery",
      ["christmas table", "tablescape", "table setting"], "christmas"),
    T("Christmas Eve traditions from around the world", ["christmas eve"], "christmas"),
    T("A Christmas morning breakfast worth waking up for", ["christmas breakfast", "morning breakfast"], "christmas"),
    T("Setting up a hot cocoa bar for a holiday gathering", ["cocoa bar", "hot chocolate bar"], "christmas"),
    T("Choosing, caring for and trimming a real Christmas tree", ["christmas tree"], "christmas"),
    T("Gingerbread house building as a family tradition", ["gingerbread house"], "christmas"),
    T("St. Nicholas Day and the tradition of filling shoes", ["st. nicholas", "saint nicholas", "st nicholas"], "christmas"),
    T("St. Lucia Day and its saffron buns", ["lucia"], "christmas"),
    T("Bringing the German Christmas market home", ["christmas market"], "christmas"),
    T("Making a fresh evergreen garland for the mantel", ["garland", "mantel"], "christmas"),
    T("Paper snowflakes and simple winter crafts with children", ["paper snowflake"], "christmas"),
    T("Figgy pudding and other forgotten Christmas desserts", ["pudding"], "christmas"),
    T("Wassailing: the old English custom of blessing the orchards", ["wassail"], "christmas"),

    # --- Winter (Nov-Feb) ---
    T("Hygge at home: the Danish art of winter coziness", ["hygge"], "winter"),
    T("Soup season: building a week of winter soups", ["soup"], "winter"),
    T("Feeding winter birds: welcoming backyard visitors", ["bird"], "winter"),
    T("Bread baking on a snowy weekend", ["bread baking", "loaf"], "winter"),
    T("Knitting your first winter scarf", ["scarf"], "winter"),
    T("Skating on frozen ponds: winter's oldest pastime", ["skating"], "winter"),
    T("Building a winter tea ritual", ["tea ritual"], "winter"),
    T("Puzzles and board games for long winter evenings", ["puzzle", "board game"], "winter"),
    T("Stargazing on cold, clear winter nights", ["stargaz"], "winter"),
    T("A winter pantry: preserves, jams and spiced nuts", ["preserves", "spiced nuts"], "winter"),
    T("Candlemas and the midpoint of winter", ["candlemas"], "winter"),

    # --- New Year window (Dec 26 - Jan 31) ---
    T("New Year's Eve traditions from around the world", ["new year's eve", "new years eve"], "newyear"),
    T("Writing a year-end letter to your future self", ["year-end", "future self"], "newyear"),
    T("Burns Night supper: a Scottish winter celebration", ["burns night"], "newyear"),
    T("Epiphany and the king cake tradition", ["epiphany", "king cake"], "newyear"),
    T("Lunar New Year at the winter table", ["lunar new year"], "newyear"),
]


def is_used(t: dict, cards: list) -> bool:
    for c in cards:
        if c.get("topic") == t["topic"]:
            return True
        hay = f"{c.get('title', '')} {c.get('slug', '').replace('-', ' ')}".lower()
        if any(k in hay for k in t["keys"]):
            return True
    return False


def available_topics(cards: list, today: datetime.date) -> list:
    return [t for t in TOPICS if in_season(t["season"], today) and not is_used(t, cards)]
