"""The large tables of the en language file, as plain literals."""

COLORS = {
    "000000": "black", "0000cd": "medium blue", "0000ff": "blue", "006400": "dark green", "008000": "green",
    "008080": "teal", "008b8b": "dark cyan", "00bfff": "deep sky blue", "00ced1": "dark turquoise",
    "00fa9a": "medium spring green", "00ff00": "lime", "00ff7f": "spring green", "00ffff": "cyan",
    "191970": "midnight blue", "1e90ff": "dodger blue", "20b2aa": "light sea green", "228b22": "forest green",
    "2e8b57": "sea green", "2f4f4f": "dark slate gray", "32cd32": "lime green", "3cb371": "medium sea green",
    "40e0d0": "turquoise", "4169e1": "royal blue", "4682b4": "steel blue", "483d8b": "dark slate blue",
    "48d1cc": "medium turquoise", "4b0082": "indigo", "556b2f": "dark olive green", "5f9ea0": "cadet blue",
    "6495ed": "cornflower blue", "66cdaa": "medium aquamarine", "696969": "dim gray", "6a5acd": "slate blue",
    "6b8e23": "olive drab", "708090": "slate gray", "778899": "light slate gray", "7b68ee": "medium slate blue",
    "7cfc00": "lawn green", "7fff00": "chartreuse", "7fffd4": "aquamarine", "800000": "maroon", "800080": "purple",
    "808000": "olive", "808080": "gray", "87ceeb": "sky blue", "87cefa": "light sky blue", "8a2be2": "blue-violet",
    "8b0000": "dark red", "8b008b": "dark magenta", "8b4513": "saddle brown", "8fbc8b": "dark sea green",
    "90ee90": "light green", "9370db": "medium purple", "9400d3": "dark violet", "9932cc": "dark orchid",
    "9acd32": "yellow-green", "a0522d": "sienna", "a52a2a": "brown", "add8e6": "light blue",
    "b0c4de": "light steel blue", "b0e0e6": "powder blue", "b22222": "firebrick", "b8860b": "dark goldenrod",
    "ba55d3": "medium orchid", "bc8f8f": "rosy brown", "bdb76b": "dark khaki", "c0c0c0": "silver",
    "cd5c5c": "indian red", "d2691e": "chocolate", "d2b48c": "tan", "d3d3d3": "light gray", "d8bfd8": "thistle",
    "da70d6": "orchid", "daa520": "goldenrod", "dc143c": "crimson", "dcdcdc": "gainsboro", "dda0dd": "plum",
    "deb887": "burlywood", "e0ffff": "light cyan", "e6e6fa": "lavender", "e9967a": "dark salmon", "ee82ee": "violet",
    "f08080": "light coral", "f0e68c": "khaki", "f0f8ff": "alice blue", "f0ffff": "azure", "f4a460": "sandy brown",
    "f5deb3": "wheat", "f5f5dc": "beige", "f5fffa": "mint cream", "f8f8ff": "ghost white", "fa8072": "salmon",
    "faebd7": "antique white", "faf0e6": "linen", "fafad2": "light goldenrod yellow", "fdf5e6": "old lace",
    "ff0000": "red", "ff00ff": "magenta", "ff1493": "deep pink", "ff6347": "tomato", "ff69b4": "hot pink",
    "ff7f50": "coral", "ff8c00": "dark orange", "ffa07a": "light salmon", "ffa500": "orange", "ffb6c1": "light pink",
    "ffc0cb": "pink", "ffd700": "gold", "ffdab9": "peach puff", "ffdead": "navajo white", "ffe4b5": "moccasin",
    "ffe4c4": "bisque", "ffe4e1": "misty rose", "ffebcd": "blanched almond", "ffefd5": "papaya whip",
    "fff0f5": "lavender blush", "fff5ee": "seashell", "fff8dc": "cornsilk", "fffacd": "lemon chiffon",
    "fffaf0": "floral white", "fffafa": "snow", "ffff00": "yellow", "ffffe0": "light yellow", "fffff0": "ivory",
    "ffffff": "white",
}
"""Seeded by `scripts/seed_colors.py en` from the ovos-color-parser palette `en-US/dot-net-colors.json`."""

_CODAS = [*"bcdfgklmnprstvxz", "ch", "sh", "th", "ng", "lp", "lb", "lt", "ld", "lk", "lch", "rp", "rb",
          "rt", "rd", "rk", "rg", "rch", "lf", "lv", "lth", "ls", "lsh", "rf", "rv", "rth", "rs", "rsh",
          "lm", "ln", "rm", "rn", "rl", "mp", "nt", "nd", "nch", "nk", "mph", "nth", "nz", "ft", "sp",
          "st", "sk", "pt", "ct", "fth", "pth", "ps", "tz", "dth", "xt", "rst"]

# USPS Publication 28 (July 2006), Appendix C1: the primary name, the common forms and the standard abbreviation of
# each street suffix. A form that two primary names share (MDW, PKWY), a form that is a whole word (Express), a
# plural form of a primary name (Tracks) and a form equal to its primary name carry no entry.
STREET_SUFFIXES = {
    "allee": "Alley", "ally": "Alley", "aly": "Alley", "anex": "Annex", "annx": "Annex", "anx": "Annex",
    "arc": "Arcade", "av": "Avenue", "ave": "Avenue", "aven": "Avenue", "avenu": "Avenue", "avn": "Avenue",
    "avnue": "Avenue", "bayoo": "Bayou", "bch": "Beach", "bg": "Burg", "bgs": "Burgs", "blf": "Bluff",
    "blfs": "Bluffs", "bluf": "Bluff", "blvd": "Boulevard", "bnd": "Bend", "bot": "Bottom", "bottm": "Bottom",
    "boul": "Boulevard", "boulv": "Boulevard", "br": "Branch", "brdge": "Bridge", "brg": "Bridge", "brk": "Brook",
    "brks": "Brooks", "brnch": "Branch", "btm": "Bottom", "byp": "Bypass", "bypa": "Bypass", "bypas": "Bypass",
    "byps": "Bypass", "byu": "Bayou", "canyn": "Canyon", "causway": "Causeway", "cen": "Center", "cent": "Center",
    "centr": "Center", "centre": "Center", "cir": "Circle", "circ": "Circle", "circl": "Circle", "cirs": "Circles",
    "clb": "Club", "clf": "Cliff", "clfs": "Cliffs", "cmn": "Common", "cmns": "Commons", "cmp": "Camp",
    "cnter": "Center", "cntr": "Center", "cnyn": "Canyon", "cor": "Corner", "cors": "Corners", "cp": "Camp",
    "cpe": "Cape", "crcl": "Circle", "crcle": "Circle", "cres": "Crescent", "crk": "Creek", "crse": "Course",
    "crsent": "Crescent", "crsnt": "Crescent", "crssng": "Crossing", "crst": "Crest", "cswy": "Causeway",
    "ct": "Court", "ctr": "Center", "ctrs": "Centers", "cts": "Courts", "curv": "Curve", "cv": "Cove", "cvs": "Coves",
    "cyn": "Canyon", "div": "Divide", "dl": "Dale", "dm": "Dam", "dr": "Drive", "driv": "Drive", "drs": "Drives",
    "drv": "Drive", "dv": "Divide", "dvd": "Divide", "est": "Estate", "ests": "Estates", "exp": "Expressway",
    "expr": "Expressway", "expw": "Expressway", "expy": "Expressway", "ext": "Extension", "extn": "Extension",
    "extnsn": "Extension", "exts": "Extensions", "fld": "Field", "flds": "Fields", "fls": "Falls", "flt": "Flat",
    "flts": "Flats", "forg": "Forge", "frd": "Ford", "frds": "Fords", "freewy": "Freeway", "frg": "Forge",
    "frgs": "Forges", "frk": "Fork", "frks": "Forks", "frry": "Ferry", "frst": "Forest", "frt": "Fort",
    "frway": "Freeway", "frwy": "Freeway", "fry": "Ferry", "ft": "Fort", "fwy": "Freeway", "gardn": "Garden",
    "gatewy": "Gateway", "gatway": "Gateway", "gdn": "Garden", "gdns": "Gardens", "gln": "Glen", "glns": "Glens",
    "grden": "Garden", "grdn": "Garden", "grdns": "Gardens", "grn": "Green", "grns": "Greens", "grov": "Grove",
    "grv": "Grove", "grvs": "Groves", "gtway": "Gateway", "gtwy": "Gateway", "harb": "Harbor", "harbr": "Harbor",
    "hbr": "Harbor", "hbrs": "Harbors", "highwy": "Highway", "hiway": "Highway", "hiwy": "Highway", "hl": "Hill",
    "hllw": "Hollow", "hls": "Hills", "holw": "Hollow", "holws": "Hollow", "hrbor": "Harbor", "ht": "Heights",
    "hts": "Heights", "hvn": "Haven", "hway": "Highway", "hwy": "Highway", "inlt": "Inlet", "is": "Island",
    "islnd": "Island", "islnds": "Islands", "iss": "Islands", "jct": "Junction", "jction": "Junction",
    "jctn": "Junction", "jctns": "Junctions", "jcts": "Junctions", "junctn": "Junction", "juncton": "Junction",
    "knl": "Knoll", "knls": "Knolls", "knol": "Knoll", "ky": "Key", "kys": "Keys", "lck": "Lock", "lcks": "Locks",
    "ldg": "Lodge", "ldge": "Lodge", "lf": "Loaf", "lgt": "Light", "lgts": "Lights", "lk": "Lake", "lks": "Lakes",
    "ln": "Lane", "lndg": "Landing", "lndng": "Landing", "lodg": "Lodge", "mdws": "Meadows", "medows": "Meadows",
    "missn": "Mission", "ml": "Mill", "mls": "Mills", "mnr": "Manor", "mnrs": "Manors", "mnt": "Mount",
    "mntain": "Mountain", "mntn": "Mountain", "mntns": "Mountains", "mountin": "Mountain", "msn": "Mission",
    "mssn": "Mission", "mt": "Mount", "mtin": "Mountain", "mtn": "Mountain", "mtns": "Mountains", "mtwy": "Motorway",
    "nck": "Neck", "opas": "Overpass", "orch": "Orchard", "orchrd": "Orchard", "ovl": "Oval", "parkwy": "Parkway",
    "pkway": "Parkway", "pkwys": "Parkways", "pky": "Parkway", "pl": "Place", "pln": "Plain", "plns": "Plains",
    "plz": "Plaza", "plza": "Plaza", "pne": "Pine", "pnes": "Pines", "pr": "Prairie", "prk": "Park", "prr": "Prairie",
    "prt": "Port", "prts": "Ports", "psge": "Passage", "pt": "Point", "pts": "Points", "rad": "Radial",
    "radiel": "Radial", "radl": "Radial", "ranches": "Ranch", "rd": "Road", "rdg": "Ridge", "rdge": "Ridge",
    "rdgs": "Ridges", "rds": "Roads", "riv": "River", "rivr": "River", "rnch": "Ranch", "rnchs": "Ranch",
    "rpd": "Rapid", "rpds": "Rapids", "rst": "Rest", "rte": "Route", "rvr": "River", "shl": "Shoal", "shls": "Shoals",
    "shoar": "Shore", "shoars": "Shores", "shr": "Shore", "shrs": "Shores", "skwy": "Skyway", "smt": "Summit",
    "spg": "Spring", "spgs": "Springs", "spng": "Spring", "spngs": "Springs", "sprng": "Spring", "sprngs": "Springs",
    "sq": "Square", "sqr": "Square", "sqre": "Square", "sqrs": "Squares", "sqs": "Squares", "squ": "Square",
    "st": "Street", "sta": "Station", "statn": "Station", "stn": "Station", "str": "Street", "stra": "Stravenue",
    "strav": "Stravenue", "straven": "Stravenue", "stravn": "Stravenue", "streme": "Stream", "strm": "Stream",
    "strt": "Street", "strvn": "Stravenue", "strvnue": "Stravenue", "sts": "Streets", "sumit": "Summit",
    "sumitt": "Summit", "ter": "Terrace", "terr": "Terrace", "tpke": "Turnpike", "trak": "Track", "trce": "Trace",
    "trfy": "Trafficway", "trk": "Track", "trks": "Track", "trl": "Trail", "trlr": "Trailer", "trlrs": "Trailer",
    "trls": "Trail", "trnpk": "Turnpike", "trwy": "Throughway", "tunel": "Tunnel", "tunl": "Tunnel",
    "tunls": "Tunnel", "tunnl": "Tunnel", "turnpk": "Turnpike", "un": "Union", "uns": "Unions", "upas": "Underpass",
    "vally": "Valley", "vdct": "Viaduct", "via": "Viaduct", "viadct": "Viaduct", "vill": "Village",
    "villag": "Village", "villg": "Village", "villiage": "Village", "vis": "Vista", "vist": "Vista", "vl": "Ville",
    "vlg": "Village", "vlgs": "Villages", "vlly": "Valley", "vly": "Valley", "vlys": "Valleys", "vst": "Vista",
    "vsta": "Vista", "vw": "View", "vws": "Views", "wl": "Well", "wls": "Wells", "wy": "Way", "xing": "Crossing",
    "xrd": "Crossroad", "xrds": "Crossroads",
}

# USPS Publication 28, Appendix B, "Two-Letter State and Possession Abbreviations", with the military "states".
STATE_CODES = (
    "AL", "AK", "AS", "AZ", "AR", "CA", "CO", "CT", "DE", "DC", "FL", "GA", "GU", "HI", "ID", "IL", "IN", "IA", "KS", "KY",
    "LA", "ME", "MD", "MA", "MI", "MN", "MS", "MO", "MT", "NE", "NV", "NH", "NJ", "NM", "NY", "NC", "ND", "MP", "OH", "OK",
    "OR", "PW", "PA", "PR", "RI", "SC", "SD", "TN", "TX", "UT", "VT", "VI", "VA", "WA", "WV", "WI", "WY", "AE", "AP", "AA",
)

FUNCTION_WORDS = ["a", "an", "the", "and", "or", "but", "so", "then", "to", "in", "on", "at", "by",
                       "for", "from", "with", "as", "after", "before", "until", "since", "when", "while", "where",
                       "he", "she", "it", "we", "they", "you", "me", "us", "his", "her", "its", "our", "their", "this",
                       "that", "there", "was", "were", "is", "are", "had", "has", "have", "many", "some", "all",
                       "now", "immediately", "today", "tonight"]

STREET_TYPES = {"St": ("Street", False), "Ave": ("Avenue", False), "Av": ("Avenue", True), "Rd": ("Road", False),
                "Blvd": ("Boulevard", False), "Ln": ("Lane", False), "Hwy": ("Highway", False),
                "Pkwy": ("Parkway", False), "Dr": ("Drive", True), "Pl": ("Place", True), "Sq": ("Square", True),
                "Ter": ("Terrace", True), "Cir": ("Circle", True), "Ct": ("Court", True)}
"""The types of street that running text abbreviates, from `STREET_SUFFIXES`, and whether the type is another word too
("Dr. Smith", "Hartford Ct")."""

SAINT_PLACES = ["Port", "Mount", "Mt", "Fort", "Lake", "Sault", "Point", "Cape", "Bay", "East", "West", "North", "South",
                "Old", "New", "Great", "Little", "Grand", "Upper", "Lower", "Church", "Cathedral"]
"""The words that open a place name with a saint: "Port St. Lucie", "Mount St. Helens", "East St. Louis"."""

SAINT_NAMES = ["Agnes", "Alban", "Albans", "Albert", "Andrew", "Andrews", "Ann", "Anne", "Annes", "Anthony", "Augustine", "Barbara", "Bart",
               "Barts", "Basil", "Benedict", "Bernard", "Bonaventure", "Boniface", "Brendan", "Bridget", "Catharines", "Catherine",
               "Cecilia", "Charles", "Christopher", "Clair", "Clare", "Cloud", "Croix", "David", "Denis", "Dominic",
               "Edmund", "Edmunds", "Elizabeth", "Elmo", "Etienne", "Francis", "Gallen", "George", "Germain", "Giles", "Gregory", "Helena", "Helens", "Ignatius",
               "Ives", "James", "Jean", "Jerome", "Joe", "John", "Johns", "Joseph", "Jude", "Kilda", "Kitts", "Laurent",
               "Lawrence", "Leonard", "Louis", "Lucia", "Lucie", "Lucy", "Luke", "Malo", "Margaret", "Mark", "Martin",
               "Mary", "Matthew", "Michael", "Monica", "Moritz", "Nicholas", "Nick", "Olaf", "Pancras", "Patrick",
               "Paul", "Pauli", "Pete", "Peter", "Petersburg", "Philip", "Pierre", "Raphael", "Regis", "Rita", "Sebastian", "Simon",
               "Stephen", "Teresa", "Theresa", "Thomas", "Tropez", "Valentine", "Vincent", "Vitus"]

STREET_NAMES = ["Baker", "Bank", "Bleecker", "Bond", "Bourbon", "Bridge", "Broad", "Broadway", "Bay", "Canal", "Cedar", "Center",
                "Centre", "Cherry", "Chestnut", "Church", "Court", "Downing", "Elm", "Fleet", "Flinders", "Front", "George",
                "Grand", "Harley", "High", "Hill", "King", "Lake", "Lime", "Main", "Maple", "Market", "Mill", "Oak", "Oxford",
                "Park", "Pearl", "Pine", "Queen", "Regent", "River", "School", "Spring", "State", "Union", "Vine", "Wall",
                "Walnut", "Water", "Willow"]
"""Common names of streets. After any other name with no lead, `St.` is also a university, as in `Boise St.`, or a cut-off
"Saint", as in `Paris St.`"""

STATE_NAMES = ["Alabama", "Alaska", "Arizona", "Arkansas", "California", "Carolina", "Colorado", "Connecticut", "Dakota",
               "Delaware", "Florida", "Georgia", "Idaho", "Illinois", "Indiana", "Iowa", "Kansas", "Kentucky", "Louisiana",
               "Maryland", "Michigan", "Minnesota", "Mississippi", "Missouri", "Montana", "Nebraska", "Nevada", "Ohio",
               "Oklahoma", "Oregon", "Penn", "Tennessee", "Texas", "Utah", "Virginia", "Washington", "Wisconsin", "Wyoming"]
"""The last words of the names of American states, and "Penn": `Ohio St.` is a university as often as a street."""

VERSE_BOOKS = ["Genesis", "Exodus", "Leviticus", "Numbers", "Deuteronomy", "Joshua", "Judges", "Ruth", "Samuel", "Kings",
               "Chronicles", "Ezra", "Nehemiah", "Esther", "Job", "Psalm", "Psalms", "Proverbs", "Ecclesiastes", "Isaiah",
               "Jeremiah", "Ezekiel", "Daniel", "Hosea", "Joel", "Amos", "Micah", "Matthew", "Mark", "Luke", "John",
               "Acts", "Romans", "Corinthians", "Galatians", "Ephesians", "Philippians", "Colossians", "Thessalonians",
               "Timothy", "Titus", "Hebrews", "James", "Peter", "Jude", "Revelation"]
"""The books of the Bible, whose chapter and verse, `John 3:16`, look like a clock time and a ratio."""

SENTENCE_OPENERS = ["A", "After", "Also", "An", "And", "Any", "Are", "As", "At", "Because", "Before", "But", "By", "Call",
                    "Can", "Come", "Continue", "Could", "Did", "Do", "Does", "For", "From", "Go", "Has", "Have", "He",
                    "Her", "Here", "His", "How", "I", "If", "In", "Is", "It", "Its", "Just", "Keep", "Let", "Make",
                    "Meet", "My", "Next", "No", "Not", "Now", "On", "Or", "Our", "Please", "She", "Should", "So",
                    "Some", "Stop", "Take", "That", "The", "Their", "Then", "There", "These", "They", "This", "Those",
                    "To", "Traffic", "Turn", "Walk", "Was", "We", "Were", "What", "When", "Where", "Which", "While",
                    "Who", "Why", "Will", "With", "Would", "Yes", "You", "Your"]
"""Words that open a sentence, so that the full stop of `on Main St. The shop is open.` ends the one before."""

COMPASS_POINTS = {"N": "north", "S": "south", "E": "east", "W": "west", "NE": "northeast", "NW": "northwest",
                  "SE": "southeast", "SW": "southwest", "NNE": "north-northeast", "ENE": "east-northeast",
                  "ESE": "east-southeast", "SSE": "south-southeast", "SSW": "south-southwest", "WSW": "west-southwest",
                  "WNW": "west-northwest", "NNW": "north-northwest"}
"""The sixteen winds and their names (Wikipedia, "Points of the compass")."""

LETTER_ONSETS = [*"bcdfghjklmnprstvwyz", "ch", "sh", "th", "ph", "wh", "qu", "pl", "bl", "cl", "gl", "pr", "br",
                      "tr", "dr", "cr", "gr", "tw", "dw", "fl", "sl", "fr", "thr", "shr", "sw", "thw", "sp", "st",
                      "sk", "sm", "sn", "sph", "spl", "sc", "scl", "spr", "str", "scr", "squ"]

REGNAL_NAMES = ["Abdullah", "Adrian", "Agapetus", "Albert", "Alexander", "Alexios", "Alfonso", "Amadeo",
                    "Amenhotep", "Anastasius", "Andronikos", "Artaxerxes", "Baldwin", "Basil", "Bela", "Béla",
                    "Benedict", "Boniface", "Callixtus", "Carl", "Carloman", "Carlos", "Catherine", "Celestine",
                    "Ceolwulf", "Charibert", "Charles", "Childebert", "Childeric", "Chilperic", "Chlothar", "Christian",
                    "Clement", "Cleomenes", "Clovis", "Conrad", "Constans", "Constantine", "Constantius", "Dagobert",
                    "Damasus", "Darius", "David", "Donald", "Duncan", "Edmund", "Edward", "Elizabeth", "Eugene",
                    "Felipe", "Felix", "Ferdinand", "Fernando", "Francis", "Franz", "Frederick", "Gelasius", "George",
                    "Gregory", "Gustav", "Hadrian", "Harold", "Henry", "Honorius", "Innocent", "Isaac", "Isabel",
                    "Isabella", "Ivan", "James", "Jan", "Jayavarman", "João", "John", "Joseph", "Julius", "Justin",
                    "Justinian", "Karl", "Kenneth", "Kirtivarman", "Konrad", "Ladislaus", "Leo", "Leopold", "Lothair",
                    "Louis", "Lucius", "Luis", "Malcolm", "Manuel", "Marcellus", "Maria", "Marinus", "Martin", "Mary",
                    "Matthias", "Maximilian", "Menander", "Michael", "Moctezuma", "Mutesa", "Napoleon",
                    "Narasimhavarman", "Nicholas", "Nikephoros", "Otto", "Parakramabahu", "Paschal", "Paul", "Pedro",
                    "Pelagius", "Peter", "Philip", "Pius", "Richard", "Robert", "Romanos", "Rudolf", "Sergius",
                    "Siemowit", "Sigebert", "Sigismund", "Sixtus", "Stanisław", "Stephen", "Sylvester", "Tehaapapa",
                    "Theodore", "Theodosius", "Theudebert", "Theuderic", "Tiberius", "Tigranes", "Tiridates", "Tvrtko",
                    "Tzath", "Urban", "Valentinian", "Victor", "Vikramaditya", "Vladimir", "Władysław", "Welf",
                    "Wilhelm", "William"]
