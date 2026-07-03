"""
Parses TheMealDB's freeform measure strings (e.g. "1 tbsp", "400g tin",
"1/2 cup", "2", "Pinch") into a (quantity, unit) pair matching our
recipe schema.

This is a heuristic, not a real unit-conversion system — documented as
a known limitation. Anything it can't confidently parse defaults to
(1, "each"), which downstream in shopping_list.py's DIRECT_UNITS table
just means "buy one" rather than crashing or dropping the ingredient.
"""

import re

FRACTION_RE = re.compile(r"^(\d+)\s+(\d+)/(\d+)")  # "1 1/2"
SIMPLE_FRACTION_RE = re.compile(r"^(\d+)/(\d+)")     # "1/2"
NUMBER_RE = re.compile(r"^(\d+(?:\.\d+)?)")           # "400", "1.5"

CONTAINER_UNITS = {
    "tin": "can", "tins": "can", "can": "can", "cans": "can",
    "jar": "jar", "jars": "jar",
    "packet": "packet", "packets": "packet", "pkt": "packet", "pkts": "packet",
    "bunch": "bunch", "bunches": "bunch",
}
CONTAINER_RE = re.compile(r"^(\d+)\s*(tins?|cans?|jars?|packets?|pkts?|bunches|bunch)\b")

MEASURE_UNIT_WORDS = {
    "tbsp": "tbsp", "tablespoon": "tbsp", "tablespoons": "tbsp",
    "tsp": "tsp", "teaspoon": "tsp", "teaspoons": "tsp",
    "cup": "cup", "cups": "cup",
    "g": "g", "gram": "g", "grams": "g",
    "kg": "kg",
    "ml": "ml",
    "l": "l", "litre": "l", "liter": "l",
    "oz": "oz", "ounce": "oz", "ounces": "oz",
    "lb": "lb", "lbs": "lb", "pound": "lb", "pounds": "lb",
    "clove": "clove", "cloves": "clove",
}


def parse_measure(measure: str) -> tuple[float, str]:
    raw = (measure or "").strip().lower()
    if not raw:
        return (1.0, "each")

    # Case 1: an explicit count of containers, e.g. "2 tins", "1 jar".
    match = CONTAINER_RE.match(raw)
    if match:
        count, word = match.groups()
        return (float(count), CONTAINER_UNITS[word])

    # Case 2: a container word appears anywhere, e.g. "400g tin" — this
    # describes ONE container's size, not a count. Ignore the weight
    # number entirely rather than misreading it as a purchase count.
    for word, unit in CONTAINER_UNITS.items():
        if re.search(rf"\b{word}\b", raw):
            return (1.0, unit)

    # Case 3: a number + recognized weight/volume unit, e.g. "400g", "1/2 cup".
    quantity = 1.0
    text = raw
    frac_match = FRACTION_RE.match(text)
    if frac_match:
        whole, num, den = frac_match.groups()
        quantity = int(whole) + (int(num) / int(den))
        text = text[frac_match.end():].strip()
    else:
        simple_frac_match = SIMPLE_FRACTION_RE.match(text)
        if simple_frac_match:
            num, den = simple_frac_match.groups()
            quantity = int(num) / int(den)
            text = text[simple_frac_match.end():].strip()
        else:
            num_match = NUMBER_RE.match(text)
            if num_match:
                quantity = float(num_match.group(1))
                text = text[num_match.end():].strip()

    for word in sorted(MEASURE_UNIT_WORDS, key=len, reverse=True):
        if re.search(rf"\b{re.escape(word)}\b", text):
            return (round(quantity, 2), MEASURE_UNIT_WORDS[word])

    if "pinch" in raw:
        return (1.0, "tsp")

    # Case 4: bare number with no recognized unit, e.g. "2", "3" — treat
    # as a plain count of the ingredient.
    if NUMBER_RE.match(raw) or SIMPLE_FRACTION_RE.match(raw) or FRACTION_RE.match(raw):
        return (round(quantity, 2), "each")

    # Case 5: descriptive text with no number, e.g. "to taste", "a pinch of".
    return (1.0, "each")
