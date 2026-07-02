#!/usr/bin/env python3
# ============================================================
#  EVAC X  ·  NYT CONNECTIONS SOLVER  ·  database backend
#  Builds the DB + interactive UI.  Run:  python build_connections.py
#  Outputs: 01_schema.sql, 02_seed_data.sql, index.html
# ============================================================
import json, sqlite3, random, re

random.seed(11)

# ------------------------------------------------------------
#  Curated puzzles.  Each: date, title, 4 categories (difficulty
#  1=yellow easy .. 4=purple hard) with 4 words, plus optional
#  "traps": a word that also SIGNALS another category (red herring).
#     trap = (word_text, other_category_index 0..3, confidence)
# ------------------------------------------------------------
# NOTE: every puzzle has 16 DISTINCT words. A "trap" is an association link:
# a word truly in category X that ALSO signals category index Y (a red herring).
PUZZLES = [
 {"date":"2024-02-01","title":"Warm Up","cats":[
    (1,"OCEANS",              ["PACIFIC","ATLANTIC","INDIAN","ARCTIC"]),
    (2,"___ WOOD",            ["DRIFT","HARD","PLY","FIRE"]),
    (3,"CHESS PIECES",        ["KING","QUEEN","BISHOP","ROOK"]),
    (4,"MONOPOLY TOKENS",     ["THIMBLE","BOOT","IRON","TOP HAT"]),
  ],"traps":[]},

 {"date":"2024-02-02","title":"Fruit Basket","cats":[
    (1,"CITRUS FRUITS",       ["LEMON","LIME","ORANGE","TANGERINE"]),
    (2,"COLORS",              ["SCARLET","INDIGO","AMBER","VIOLET"]),
    (3,"TECH GIANTS",         ["APPLE","ORACLE","META","AMAZON"]),
    (4,"WORLD RIVERS",        ["NILE","THAMES","GANGES","VOLGA"]),
  ],"traps":[("ORANGE",1,0.58),("LIME",1,0.42),("AMAZON",3,0.75)]},

 {"date":"2024-02-03","title":"Double Meanings","cats":[
    (1,"GYM EQUIPMENT",       ["WEIGHT","BENCH","ROPE","MAT"]),
    (2,"___ COURT",           ["TENNIS","SUPREME","FOOD","BASKETBALL"]),
    (3,"CARD SUITS",          ["HEARTS","SPADES","CLUBS","DIAMONDS"]),
    (4,"DOG BREEDS",          ["BOXER","PUG","BEAGLE","POODLE"]),
  ],"traps":[("BENCH",1,0.55),("BOXER",0,0.55)]},

 {"date":"2024-02-04","title":"On the Menu","cats":[
    (1,"PASTA SHAPES",        ["PENNE","FUSILLI","RIGATONI","ORZO"]),
    (2,"COFFEE DRINKS",       ["LATTE","MOCHA","ESPRESSO","AMERICANO"]),
    (3,"___ SAUCE",           ["SOY","HOT","FISH","TARTAR"]),
    (4,"SPICE RACK",          ["CUMIN","PAPRIKA","NUTMEG","CLOVE"]),
  ],"traps":[("HOT",1,0.35)]},

 {"date":"2024-02-05","title":"Screen Time","cats":[
    (1,"SOCIAL APPS",         ["TIKTOK","SNAPCHAT","REDDIT","DISCORD"]),
    (2,"STREAMING SERVICES",  ["NETFLIX","HULU","PRIME","MAX"]),
    (3,"___ REMOTE",          ["TV","WORK","CAR","UNIVERSAL"]),
    (4,"BIRDS",               ["ROBIN","CARDINAL","PEACOCK","SWIFT"]),
  ],"traps":[("PEACOCK",1,0.66),("SWIFT",1,0.30),("UNIVERSAL",1,0.32)]},

 {"date":"2024-02-06","title":"Sporty","cats":[
    (1,"TENNIS TERMS",        ["ACE","LOVE","FAULT","DEUCE"]),
    (2,"BOXING TERMS",        ["JAB","HOOK","BOUT","CANVAS"]),
    (3,"___ + BALL",          ["BASE","BASKET","VOLLEY","FOOT"]),
    (4,"POKER TERMS",         ["RIVER","FLOP","BLIND","CALL"]),
  ],"traps":[("ACE",3,0.38)]},

 {"date":"2024-02-07","title":"Feeling Blue","cats":[
    (1,"SHADES OF BLUE",      ["NAVY","AZURE","COBALT","TEAL"]),
    (2,"US MILITARY BRANCHES",["ARMY","MARINES","SPACE FORCE","AIR FORCE"]),
    (3,"EMOTIONS",            ["JOY","ANGER","FEAR","DISGUST"]),
    (4,"PIXAR MOVIES",        ["UP","COCO","LUCA","SOUL"]),
  ],"traps":[("NAVY",1,0.60),("JOY",3,0.45),("SOUL",2,0.66),("FEAR",3,0.30)]},

 {"date":"2024-02-08","title":"Wordplay Wednesday","cats":[
    (1,"KITCHEN TOOLS",       ["WHISK","LADLE","GRATER","PEELER"]),
    (2,"WEATHER + Y",         ["RAIN","STORM","CLOUD","WIND"]),
    (3,"DANCE STYLES",        ["TANGO","WALTZ","SWING","FOXTROT"]),
    (4,"MEXICAN FOODS",       ["TACO","SALSA","NACHO","FAJITA"]),
  ],"traps":[("SALSA",2,0.60)]},

 {"date":"2024-02-09","title":"Space & Myth","cats":[
    (1,"PLANETS",             ["MARS","VENUS","JUPITER","NEPTUNE"]),
    (2,"ROMAN GODS",          ["APOLLO","JUNO","PLUTO","DIANA"]),
    (3,"CAR BRANDS",          ["SATURN","MERCURY","LINCOLN","TESLA"]),
    (4,"CHOCOLATE BARS",      ["TWIX","BOUNTY","MILKY WAY","SNICKERS"]),
  ],"traps":[("MARS",3,0.58),("MARS",1,0.40),("VENUS",1,0.45),
             ("SATURN",0,0.50),("MERCURY",0,0.45)]},

 {"date":"2024-02-10","title":"Music Notes","cats":[
    (1,"INSTRUMENTS",         ["VIOLIN","CELLO","OBOE","HARP"]),
    (2,"MUSIC GENRES",        ["JAZZ","BLUES","ROCK","FOLK"]),
    (3,"TAYLOR SWIFT ALBUMS", ["RED","LOVER","FOLKLORE","1989"]),
    (4,"___ + STAR",          ["POP","SUPER","MOVIE","NORTH"]),
  ],"traps":[("ROCK",3,0.55),("FOLK",2,0.35),("POP",1,0.68)]},

 {"date":"2024-02-11","title":"Around the House","cats":[
    (1,"BEDROOM FURNITURE",   ["DRESSER","NIGHTSTAND","WARDROBE","BED"]),
    (2,"___ ROOM",            ["BATH","LIVING","MUSH","BALL"]),
    (3,"CLEANING SUPPLIES",   ["MOP","SPONGE","BLEACH","BROOM"]),
    (4,"SPONGEBOB CHARACTERS",["PATRICK","SQUIDWARD","KRABS","SANDY"]),
  ],"traps":[("SPONGE",3,0.55),("BED",1,0.40)]},

 {"date":"2024-02-12","title":"Grand Finale","cats":[
    (1,"WEATHER",             ["RAIN","SNOW","HAIL","SLEET"]),
    (2,"GREETINGS",           ["HELLO","HI","HEY","YO"]),
    (3,"TAXI ACTIONS",        ["FLAG","WAVE","WHISTLE","SIGNAL"]),
    (4,"ROYAL VERBS",         ["CROWN","REIGN","RULE","ANOINT"]),
  ],"traps":[("HAIL",1,0.55),("HAIL",3,0.50),("WAVE",0,0.35)]},

 {"date":"2024-02-13","title":"Berry Nice","cats":[
    (1,"FRUITS",              ["MANGO","PEACH","PLUM","KIWI"]),
    (2,"___ BERRY",           ["STRAW","BLUE","RASP","CRAN"]),
    (3,"SHADES OF RED",       ["CRIMSON","RUBY","CHERRY","ROSE"]),
    (4,"JAMES BOND ACTORS",   ["CRAIG","MOORE","CONNERY","DALTON"]),
  ],"traps":[("CHERRY",0,0.42)]},

 {"date":"2024-02-14","title":"Game Night","cats":[
    (1,"CARD GAMES",          ["POKER","BRIDGE","RUMMY","SOLITAIRE"]),
    (2,"DICE GAMES",          ["YAHTZEE","CRAPS","BUNCO","FARKLE"]),
    (3,"CHESS TERMS",         ["CHECK","MATE","CASTLE","PAWN"]),
    (4,"AUSSIE SLANG",        ["ARVO","BREKKIE","SNAG","SHEILA"]),
  ],"traps":[]},

 {"date":"2024-02-15","title":"Body of Work","cats":[
    (1,"LEG PARTS",           ["SHIN","CALF","THIGH","ANKLE"]),
    (2,"BABY ANIMALS",        ["FOAL","KID","LAMB","PIGLET"]),
    (3,"___ BONE",            ["JAW","COLLAR","WISH","FUNNY"]),
    (4,"TYPES OF HUMOR",      ["SATIRE","IRONY","SLAPSTICK","PARODY"]),
  ],"traps":[("CALF",1,0.50),("FUNNY",3,0.50)]},

 {"date":"2024-02-16","title":"Tech Talk","cats":[
    (1,"PROGRAMMING LANGUAGES",["PYTHON","RUST","SCALA","KOTLIN"]),
    (2,"SNAKES",              ["COBRA","VIPER","MAMBA","ADDER"]),
    (3,"___ SCRIPT",          ["JAVA","TYPE","POST","MANU"]),
    (4,"NBA TEAMS",           ["HEAT","JAZZ","NETS","BUCKS"]),
  ],"traps":[("JAVA",0,0.55)]},

 {"date":"2024-02-17","title":"Weather or Not","cats":[
    (1,"CLOUD TYPES",         ["CIRRUS","CUMULUS","STRATUS","NIMBUS"]),
    (2,"___ STORM",           ["THUNDER","SAND","SNOW","BRAIN"]),
    (3,"GREEK LETTERS",       ["ALPHA","BETA","GAMMA","OMEGA"]),
    (4,"AIRLINES",            ["DELTA","UNITED","SPIRIT","FRONTIER"]),
  ],"traps":[("DELTA",2,0.55)]},

 {"date":"2024-02-18","title":"At the Movies","cats":[
    (1,"SPIELBERG FILMS",     ["JAWS","ET","HOOK","MUNICH"]),
    (2,"FISH",                ["BASS","PIKE","SOLE","CARP"]),
    (3,"GUITAR PARTS",        ["NECK","BRIDGE","FRET","TUNER"]),
    (4,"THINGS WITH TEETH",   ["COMB","SAW","ZIPPER","GEAR"]),
  ],"traps":[("BASS",2,0.50)]},

 {"date":"2024-02-19","title":"Class Time","cats":[
    (1,"SHAPES",              ["CIRCLE","SQUARE","OVAL","RHOMBUS"]),
    (2,"MARTIAL ARTS",        ["KARATE","JUDO","KENDO","AIKIDO"]),
    (3,"PUNCTUATION",         ["COMMA","COLON","DASH","HYPHEN"]),
    (4,"GYM CLASS GAMES",     ["DODGEBALL","RELAY","KICKBALL","TAG"]),
  ],"traps":[("DASH",3,0.40)]},

 {"date":"2024-02-20","title":"Money Matters","cats":[
    (1,"CURRENCIES",          ["PESO","YEN","EURO","RAND"]),
    (2,"___ MARKET",          ["STOCK","FLEA","SUPER","BLACK"]),
    (3,"STOCK ACTIONS",       ["BUY","SELL","HOLD","SHORT"]),
    (4,"T-SHIRT SIZES",       ["SMALL","MEDIUM","LARGE","TALL"]),
  ],"traps":[("STOCK",2,0.45)]},

 {"date":"2024-02-21","title":"Animal Kingdom","cats":[
    (1,"BIG CATS",            ["LION","TIGER","LEOPARD","JAGUAR"]),
    (2,"CAR BRANDS",          ["FORD","HONDA","DODGE","TESLA"]),
    (3,"___ FISH",            ["CAT","JELLY","SWORD","STAR"]),
    (4,"CONSTELLATIONS",      ["LEO","ORION","LYRA","DRACO"]),
  ],"traps":[("JAGUAR",1,0.55),("LEO",0,0.40)]},

 {"date":"2024-02-22","title":"Water World","cats":[
    (1,"OCEANS",              ["PACIFIC","ATLANTIC","INDIAN","ARCTIC"]),
    (2,"___ WATER",           ["SALT","FRESH","RAIN","TAP"]),
    (3,"SWIMMING STROKES",    ["FREE","BACK","BREAST","FLY"]),
    (4,"INSECTS",             ["BEETLE","ANT","WASP","MOTH"]),
  ],"traps":[("FLY",3,0.45)]},

 {"date":"2024-02-23","title":"Music Hall","cats":[
    (1,"WOODWINDS",           ["FLUTE","CLARINET","OBOE","BASSOON"]),
    (2,"THE BEATLES",         ["JOHN","PAUL","GEORGE","RINGO"]),
    (3,"SODA BRANDS",         ["COKE","PEPSI","FANTA","SPRITE"]),
    (4,"DANCE MOVES",         ["FLOSS","DAB","MOONWALK","TWIST"]),
  ],"traps":[]},

 {"date":"2024-02-24","title":"Seven Wonders","cats":[
    (1,"CONTINENTS",          ["ASIA","AFRICA","EUROPE","OCEANIA"]),
    (2,"ANCIENT WONDERS",     ["PYRAMID","COLOSSUS","LIGHTHOUSE","GARDENS"]),
    (3,"___ CAP",             ["KNEE","NIGHT","HUB","ICE"]),
    (4,"BASEBALL POSITIONS",  ["PITCHER","CATCHER","SHORTSTOP","OUTFIELD"]),
  ],"traps":[]},

 {"date":"2024-02-25","title":"Grand Finale II","cats":[
    (1,"SEASONS",             ["SPRING","SUMMER","FALL","WINTER"]),
    (2,"___ ROLL",            ["DRUM","ROCK","BARREL","EGG"]),
    (3,"MATTRESS SIZES",      ["TWIN","FULL","KING","QUEEN"]),
    (4,"CARD GAME ACTIONS",   ["DEAL","SHUFFLE","FOLD","BLUFF"]),
  ],"traps":[("SPRING",1,0.45),("FALL",1,0.30)]},
]

# ------------------------------------------------------------
#  Build relational rows  (3NF: word has NO puzzle_id -> derived
#  transitively via category_id -> puzzle_id)
# ------------------------------------------------------------
TRUE_CONF = {1:0.92, 2:0.82, 3:0.72, 4:0.60}   # solver clarity by difficulty
COLOR     = {1:"#f9df6d",2:"#a0c35a",3:"#b0c4ef",4:"#ba81c5"}

puzzles=[]; categories=[]; words=[]; assoc=[]
pid=cid=wid=0
for pz in PUZZLES:
    pid+=1
    puzzles.append({"id":pid,"date":pz["date"],"title":pz["title"]})
    catids=[]; wordrows=[]
    for (diff,name,ws) in pz["cats"]:
        cid+=1; catids.append(cid)
        categories.append({"id":cid,"puzzle":pid,"name":name,"difficulty":diff})
        for wtext in ws:
            wid+=1
            clean=wtext.strip()                 # trailing spaces keep ids unique
            words.append({"id":wid,"text":clean,"cat":cid,"difficulty":diff})
            wordrows.append((wid,clean))
            assoc.append({"word":wid,"cat":cid,"conf":TRUE_CONF[diff]})  # true signal
    # traps: attach the red-herring association to the matching word text
    for (wtext,other_idx,conf) in pz.get("traps",[]):
        target_cat=catids[other_idx]
        for (w_id,w_clean) in wordrows:
            if w_clean==wtext.strip():
                assoc.append({"word":w_id,"cat":target_cat,"conf":conf})
                break

# ------------------------------------------------------------
#  SQL (PostgreSQL + SQLite variants)
# ------------------------------------------------------------
SCHEMA_PG = """-- EVAC X · NYT Connections solver — schema (PostgreSQL, 3NF)
DROP TABLE IF EXISTS association CASCADE;
DROP TABLE IF EXISTS word        CASCADE;
DROP TABLE IF EXISTS category    CASCADE;
DROP TABLE IF EXISTS puzzle      CASCADE;

CREATE TABLE puzzle (
    puzzle_id   INT PRIMARY KEY,
    puzzle_date DATE NOT NULL,
    title       VARCHAR(60) NOT NULL);

CREATE TABLE category (
    category_id INT PRIMARY KEY,
    puzzle_id   INT NOT NULL REFERENCES puzzle(puzzle_id),
    name        VARCHAR(60) NOT NULL,
    difficulty  INT NOT NULL CHECK (difficulty BETWEEN 1 AND 4));  -- 1=yellow..4=purple

-- A word belongs to exactly ONE (true) category. No puzzle_id here:
-- it is transitively dependent via category_id -> puzzle_id (3NF).
CREATE TABLE word (
    word_id     INT PRIMARY KEY,
    text        VARCHAR(40) NOT NULL,
    category_id INT NOT NULL REFERENCES category(category_id));

-- Solver knowledge: how strongly a word SIGNALS a category (0..1).
-- Includes the true category (high) AND red-herring links (M:N).
CREATE TABLE association (
    word_id     INT NOT NULL REFERENCES word(word_id),
    category_id INT NOT NULL REFERENCES category(category_id),
    confidence  NUMERIC(3,2) NOT NULL CHECK (confidence BETWEEN 0 AND 1),
    PRIMARY KEY (word_id, category_id));

CREATE INDEX idx_cat_puzzle ON category(puzzle_id);
CREATE INDEX idx_word_cat   ON word(category_id);
CREATE INDEX idx_assoc_word ON association(word_id);
CREATE INDEX idx_assoc_cat  ON association(category_id);
"""

def inserts(pg=True):
    q="'"
    L=[]
    for p in puzzles:
        L.append(f"INSERT INTO puzzle VALUES ({p['id']},'{p['date']}','{p['title']}');")
    for c in categories:
        L.append(f"INSERT INTO category VALUES ({c['id']},{c['puzzle']},'{c['name']}',{c['difficulty']});")
    for w in words:
        L.append(f"INSERT INTO word VALUES ({w['id']},'{w['text'].replace(q, q+q)}',{w['cat']});")
    for a in assoc:
        L.append(f"INSERT INTO association VALUES ({a['word']},{a['cat']},{a['conf']:.2f});")
    return "\n".join(L)

SCHEMA_SQLITE = (SCHEMA_PG.replace(" CASCADE","")
    .replace("INT PRIMARY KEY","INTEGER PRIMARY KEY")
    .replace("DATE NOT NULL","TEXT NOT NULL")
    .replace("VARCHAR(60)","TEXT").replace("VARCHAR(40)","TEXT")
    .replace("NUMERIC(3,2)","REAL"))

open("01_schema.sql","w",encoding="utf-8").write(SCHEMA_PG)
open("02_seed_data.sql","w",encoding="utf-8").write(SCHEMA_PG+"\n-- seed data\n"+inserts()+"\n")

# ------------------------------------------------------------
#  Solver queries (SQLite) + build DB + compute payload
# ------------------------------------------------------------
con=sqlite3.connect(":memory:")
con.executescript(SCHEMA_SQLITE); con.executescript(inserts(pg=False))

# Q2: which group to guess first = highest average confidence of its true words
Q_ORDER="""
SELECT c.category_id, c.name, c.difficulty, ROUND(AVG(a.confidence),3) AS group_conf
FROM category c
JOIN word w        ON w.category_id=c.category_id
JOIN association a ON a.word_id=w.word_id AND a.category_id=c.category_id
WHERE c.puzzle_id=:p
GROUP BY c.category_id,c.name,c.difficulty
ORDER BY group_conf DESC;
"""

# Q3: solver's single best guess per word + trap flag (window function)
Q_TRAP="""
WITH best AS (
  SELECT a.word_id, a.category_id, a.confidence,
         ROW_NUMBER() OVER (PARTITION BY a.word_id ORDER BY a.confidence DESC) rn
  FROM association a)
SELECT w.text, tc.name AS true_category, bc.name AS solver_guess,
       ROUND(b.confidence,2) AS conf,
       CASE WHEN w.category_id<>b.category_id THEN 'TRAP' ELSE 'ok' END AS flag
FROM word w
JOIN best b     ON b.word_id=w.word_id AND b.rn=1
JOIN category tc ON tc.category_id=w.category_id
JOIN category bc ON bc.category_id=b.category_id
WHERE tc.puzzle_id=:p
ORDER BY flag DESC, w.text;
"""

# per-puzzle payload for the UI
payload_puzzles=[]
for p in puzzles:
    cats=con.execute(Q_ORDER,{"p":p["id"]}).fetchall()  # already ordered by conf desc
    order=[c[0] for c in cats]
    catmeta={c[0]:{"id":c[0],"name":c[1],"difficulty":c[2],"conf":c[3]} for c in cats}
    ws=con.execute("""SELECT w.word_id,w.text,w.category_id,c.difficulty
                      FROM word w JOIN category c ON c.category_id=w.category_id
                      WHERE c.puzzle_id=? ORDER BY w.word_id""",(p["id"],)).fetchall()
    wl=[{"id":r[0],"text":r[1],"cat":r[2],"difficulty":r[3]} for r in ws]
    random.Random(p["id"]).shuffle(wl)   # shuffled grid
    traps=[{"text":r[0],"guess":r[2]} for r in con.execute(Q_TRAP,{"p":p["id"]}).fetchall() if r[4]=="TRAP"]
    payload_puzzles.append({"id":p["id"],"date":p["date"],"title":p["title"],
        "categories":[catmeta[cid] for cid in order],"order":order,"words":wl,"traps":traps})

# quick sanity print
print(f"Rows: puzzles={len(puzzles)} categories={len(categories)} words={len(words)} "
      f"associations={len(assoc)}  (total={len(puzzles)+len(categories)+len(words)+len(assoc)})")
demo=payload_puzzles[1]
print(f"\nDemo puzzle '{demo['title']}' — solver's start order (most confident first):")
for c in demo["categories"]:
    print(f"   {['','yellow','green','blue','purple'][c['difficulty']]:7} {c['name']:18} conf={c['conf']}")
print("   trap words:", ", ".join(t["text"] for t in demo["traps"]) or "none")

payload={"puzzles":payload_puzzles,"colors":COLOR,
         "orderSql":Q_ORDER.strip(),"trapSql":Q_TRAP.strip()}
DB_SQL=SCHEMA_SQLITE+"\n"+inserts(pg=False)

tpl=open("_connections.html","r",encoding="utf-8").read()
tpl=tpl.replace("/*__DATA__*/","const DATA = "+json.dumps(payload)+";")
tpl=tpl.replace("/*__DBSQL__*/","const DB_SQL = "+json.dumps(DB_SQL)+";")
open("index.html","w",encoding="utf-8").write(tpl)
print("\nWrote 01_schema.sql, 02_seed_data.sql, index.html")
