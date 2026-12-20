#!/usr/bin/env python3
"""Random sparks for collision brainstorming. Usage: python spark.py [n=6] [--seed N]
Prints n random picks from each bucket (Indian moments, psychology effects, history events,
big words, formats, lenses) plus 5 forced pairs. Pure stdlib; also pulls the domain-import
list from ../brainstorming/data/constraints.json when that skill is installed."""
import json, os, random, sys

MOMENTS = ["relatives ke taane", "Sharma ji ka beta", "result day", "Kota coaching", "5 baje ka alarm",
           "month end salary", "EMI", "chai tapri pe UPI", "Flipkart sale", "MRP", "traffic challan",
           "WhatsApp forward", "family group good morning", "cricket superstition", "bargaining",
           "log kya kahenge", "train waiting list", "line todna", "horn bajana", "power cut",
           "board exam ka darr", "rishte ki photo", "Diwali safai", "January gym", "engineer ban jao",
           "hostel mess", "2 baje ki reels", "OTP scam", "fake discount", "Maggi 2 minute", "shaadi ka kharcha",
           "school ki prayer", "tuition", "Sunday ka Doordarshan", "ration card", "pani ki tanki"]
EFFECTS = ["anchoring", "loss aversion", "social proof", "sunk cost", "survivorship bias", "confirmation bias",
           "Dunning-Kruger", "spotlight effect", "gambler's fallacy", "bystander effect", "decoy effect",
           "scarcity", "authority bias", "halo effect", "planning fallacy", "hindsight bias",
           "learned helplessness", "mere exposure", "reciprocity", "choice overload", "Zeigarnik effect",
           "peak-end rule", "Barnum effect", "Pygmalion effect", "Overton window", "Goodhart's law"]
HISTORY = ["1947 Partition", "1952 pehla chunav", "1966 Tashkent", "1975 Emergency", "1976 seat freeze",
           "1983 World Cup", "1984", "1991 liberalisation", "1992 Harshad Mehta", "1998 Pokhran",
           "2001 Parliament attack", "2008 Mumbai", "2011 Anna andolan", "2016 notebandi", "2017 GST",
           "2019 Article 370", "2020 lockdown", "2020 TikTok ban", "Mughal darbar", "Ashoka", "Ain-i-Akbari",
           "East India Company", "1857", "Dandi March", "Green Revolution", "Operation Flood"]
WORDS = ["federalism", "secular", "socialist", "sovereign", "republic", "populism", "propaganda", "sedition",
         "nationalism", "reservation", "inflation", "GDP", "monopoly", "lobbying", "anti-defection", "whip",
         "census", "UCC", "judicial review", "RTI", "PIL", "censorship", "coalition", "privatisation"]
FORMATS = ["then-vs-now numbers + kyun?", "quiz with real objects", "teen khabrein", "myth kill",
           "mystery person (naam 75% pe)", "before→after flip", "viewer is the character", "one person, one want",
           "dated cold open", "act out the absurd", "two sides debate", "countdown with best last"]
LENSES = ["cricket commentator", "magician", "lawyer", "doctor", "chef", "detective", "stock trader",
          "wedding planner", "RJ", "1990 ka news anchor", "scientist", "kabaddi coach"]


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    n = int(args[0]) if args else 6
    if "--seed" in sys.argv:
        random.seed(int(sys.argv[sys.argv.index("--seed") + 1]))
    lenses = list(LENSES)
    cj = os.path.join(os.path.dirname(__file__), "..", "..", "brainstorming", "data", "constraints.json")
    try:
        data = json.load(open(cj, encoding="utf-8"))
        for v in data.values() if isinstance(data, dict) else []:
            if isinstance(v, list) and v and isinstance(v[0], str) and len(v) > 20 and "would" in " ".join(v[:3]).lower():
                lenses += v
                break
    except Exception:
        pass
    buckets = {"Indian moments": MOMENTS, "Psychology effects": EFFECTS, "History": HISTORY,
               "Big words": WORDS, "Formats": FORMATS, "Lenses": lenses}
    for k, v in buckets.items():
        print(f"{k}: " + " | ".join(random.sample(v, min(n, len(v)))))
    print("\nForced pairs (link them in one line, keep the surprising ones):")
    keys = list(buckets)
    for _ in range(5):
        a, b = random.sample(keys, 2)
        print(f"  {random.choice(buckets[a])}  ×  {random.choice(buckets[b])}")


if __name__ == "__main__":
    main()
