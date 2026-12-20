"""Automatic race topics: any World Bank indicator -> verified config for bar_race_gen.py (no hand-written captions).

    python race_auto.py list                 # topic bank
    python race_auto.py build mobile co2     # fetch data (if needed) + build data/race/<slug>.json + print the story
Every caption is computed from the numbers (who passed whom, when, by how much); nothing is written by hand, so nothing can be wrong.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import race_topics as RT  # noqa

HL = "PAK"
# slug -> indicator + wording. fmt: count | usd | mt | num
BANK = {
    "mobile": dict(ind="IT.CEL.SETS", t1="TOP 10 COUNTRIES BY", t2="MOBILE PHONE SUBSCRIPTIONS", fmt="count", more="more mobile subscriptions",
                   what="mobile phone subscriptions", src="mobile cellular subscriptions", min_y=1990),
    "co2": dict(ind="EN.GHG.CO2.MT.CE.AR5", t1="TOP 10 COUNTRIES BY", t2="CO2 EMISSIONS", fmt="mt", more="more CO2 (tonnes)",
                what="CO2 emissions", src="CO2 emissions, tonnes", min_y=1970),
    "military": dict(ind="MS.MIL.XPND.CD", t1="TOP 10 BIGGEST", t2="MILITARY SPENDERS", fmt="usd", more="more military spending",
                     what="military spending", src="military expenditure, current US dollars", min_y=1960),
    "exports": dict(ind="NE.EXP.GNFS.CD", t1="TOP 10 BIGGEST", t2="EXPORTERS", fmt="usd", more="more exports",
                    what="exports", src="exports of goods and services, current US dollars", min_y=1960),
    "remittances": dict(ind="BX.TRF.PWKT.CD.DT", t1="TOP 10 COUNTRIES THAT", t2="RECEIVE MOST REMITTANCES", fmt="usd", more="more money received",
                        what="remittances", src="personal remittances received, current US dollars", min_y=1990),
    "tourists": dict(ind="ST.INT.ARVL", t1="TOP 10 MOST VISITED", t2="COUNTRIES", fmt="count", more="more tourists",
                     what="tourist arrivals", src="international tourist arrivals", min_y=1995),
    "imports": dict(ind="NE.IMP.GNFS.CD", t1="TOP 10 BIGGEST", t2="IMPORTERS", fmt="usd", more="more imports",
                    what="imports", src="imports of goods and services, current US dollars", min_y=1960),
    "manufacturing": dict(ind="NV.IND.MANF.CD", t1="TOP 10 BIGGEST", t2="MANUFACTURERS", fmt="usd", more="more factory output",
                          what="manufacturing output", src="manufacturing value added, current US dollars", min_y=1960),
    "agriculture": dict(ind="NV.AGR.TOTL.CD", t1="TOP 10 BIGGEST", t2="FARMING ECONOMIES", fmt="usd", more="more farm output",
                        what="agriculture output", src="agriculture value added, current US dollars", min_y=1960),
    "consumption": dict(ind="NE.CON.PRVT.CD", t1="TOP 10 BIGGEST", t2="CONSUMER SPENDERS", fmt="usd", more="more household spending",
                        what="household spending", src="household final consumption, current US dollars", min_y=1960),
    "reserves": dict(ind="FI.RES.TOTL.CD", t1="TOP 10 BIGGEST", t2="FOREIGN RESERVES", fmt="usd", more="more reserves",
                     what="foreign reserves", src="total reserves incl. gold, current US dollars", min_y=1960),
    "urban": dict(ind="SP.URB.TOTL", t1="TOP 10 COUNTRIES WITH MOST", t2="CITY PEOPLE", fmt="count", more="more people in cities",
                  what="urban population", src="urban population", min_y=1960),
    "aid": dict(ind="DT.ODA.ODAT.CD", t1="TOP 10 COUNTRIES THAT", t2="RECEIVE MOST AID", fmt="usd", more="more foreign aid",
                what="foreign aid received", src="net official development assistance received, current US dollars", min_y=1960),
    "tourism_money": dict(ind="ST.INT.RCPT.CD", t1="TOP 10 COUNTRIES THAT", t2="EARN MOST FROM TOURISTS", fmt="usd", more="more tourism income",
                          what="tourism income", src="international tourism receipts, current US dollars", min_y=1995),
    "labor": dict(ind="SL.TLF.TOTL.IN", t1="TOP 10 BIGGEST", t2="WORKFORCES", fmt="count", more="more workers",
                  what="workforce size", src="total labor force", min_y=1990),
    "pop": dict(done=True), "gdp": dict(done=True),
}


def _add(slug, ind, t1, t2, fmt, more, what, src, min_y=1960):
    BANK[slug] = dict(ind=ind, t1=t1, t2=t2, fmt=fmt, more=more, what=what, src=src, min_y=min_y)


BANK["remittances"]["ind"] = "BX.TRF.PWKR.CD.DT"  # corrected World Bank code
_add("remitpaid", "BM.TRF.PWKR.CD.DT", "TOP 10 COUNTRIES THAT", "SEND MOST MONEY ABROAD", "usd", "more money sent abroad", "money sent abroad",
     "personal remittances paid, current US dollars", 1980)
_add("ictexp", "BX.GSR.CCIS.CD", "TOP 10 BIGGEST", "IT SERVICE EXPORTERS", "usd", "more IT service exports", "IT service exports",
     "ICT service exports, current US dollars", 1995)
_add("royalty", "BX.GSR.ROYL.CD", "TOP 10 COUNTRIES THAT EARN MOST", "FROM PATENTS AND BRANDS", "usd", "more patent and brand income", "patent and brand income",
     "intellectual property receipts, current US dollars", 2000)
_add("airfreight", "IS.AIR.GOOD.MT.K1", "TOP 10 BIGGEST", "AIR CARGO COUNTRIES", "num", "more air cargo (million ton-km)", "air cargo",
     "air freight, million ton-km", 1970)
_add("water", "ER.H2O.FWTL.K3", "TOP 10 COUNTRIES THAT", "USE MOST FRESH WATER", "dec1", "more water used (billion cubic meters)", "fresh water use",
     "annual freshwater withdrawals, billion cubic meters", 1987)
_add("bigcity", "EN.URB.LCTY", "TOP 10 COUNTRIES WITH", "THE BIGGEST MEGACITIES", "count", "more people in the biggest city", "megacity size",
     "population in the largest city", 1960)
_add("mcity", "EN.URB.MCTY", "TOP 10 COUNTRIES WITH MOST", "BIG-CITY PEOPLE (1M+)", "count", "more people in cities over 1 million", "big-city population",
     "population in cities of over 1 million", 1960)
_add("servexp", "BX.GSR.NFSV.CD", "TOP 10 BIGGEST", "SERVICE EXPORTERS", "usd", "more service exports", "service exports",
     "service exports (balance of payments), current US dollars", 1977)
_add("servimp", "BM.GSR.NFSV.CD", "TOP 10 BIGGEST", "SERVICE IMPORTERS", "usd", "more service imports", "service imports",
     "service imports (balance of payments), current US dollars", 1977)
_add("rural", "SP.RUR.TOTL", "TOP 10 COUNTRIES WITH MOST", "VILLAGE PEOPLE", "count", "more people in rural areas", "rural population", "rural population", 1960)
_add("pop65", "SP.POP.65UP.TO", "TOP 10 COUNTRIES WITH MOST", "OLDER PEOPLE (65+)", "count", "more people aged 65 and above", "older people", "population aged 65 and above", 1960)
_add("kids", "SP.POP.0014.TO", "TOP 10 COUNTRIES WITH MOST", "CHILDREN (0-14)", "count", "more children aged 0 to 14", "children", "population aged 0 to 14", 1960)
_add("workage", "SP.POP.1564.TO", "TOP 10 COUNTRIES WITH MOST", "WORKING-AGE PEOPLE", "count", "more people aged 15 to 64", "working-age people", "population aged 15 to 64", 1960)
_add("broadband", "IT.NET.BBND", "TOP 10 COUNTRIES BY", "BROADBAND INTERNET LINES", "num", "more broadband subscriptions", "broadband internet",
     "fixed broadband subscriptions", 2002)
_add("landlines", "IT.MLT.MAIN", "TOP 10 COUNTRIES BY", "FIXED PHONE LINES", "num", "more fixed phone lines", "fixed phone lines", "fixed telephone subscriptions", 1960)
_add("airpax", "IS.AIR.PSGR", "TOP 10 COUNTRIES BY", "AIR PASSENGERS", "num", "more air passengers", "air passengers", "air passengers carried", 1970)
_add("patents", "IP.PAT.RESD", "TOP 10 COUNTRIES BY", "PATENT APPLICATIONS", "num", "more patent applications", "patent applications",
     "patent applications by residents", 1992)
_add("cereal", "AG.PRD.CREL.MT", "TOP 10 BIGGEST", "GRAIN PRODUCERS", "num", "more grain (metric tons)", "grain production", "cereal production, metric tons", 1961)
_add("agland", "AG.LND.AGRI.K2", "TOP 10 COUNTRIES WITH", "THE MOST FARMLAND", "num", "more farmland (square km)", "farmland", "agricultural land, square km", 1961)
_add("forest", "AG.LND.FRST.K2", "TOP 10 COUNTRIES WITH", "THE MOST FOREST", "num", "more forest (square km)", "forest area", "forest area, square km", 1990)
_add("fish", "ER.FSH.PROD.MT", "TOP 10 BIGGEST", "FISH PRODUCERS", "num", "more fish (metric tons)", "fish production", "total fisheries production, metric tons", 1960)
_add("aqua", "ER.FSH.AQUA.MT", "TOP 10 BIGGEST", "FISH FARMING COUNTRIES", "num", "more farmed fish (metric tons)", "fish farming", "aquaculture production, metric tons", 1976)
_add("ghg", "EN.GHG.ALL.MT.CE.AR5", "TOP 10 COUNTRIES BY", "GREENHOUSE GASES", "mt", "more greenhouse gas (tonnes of CO2 equivalent)", "greenhouse gas emissions",
     "total greenhouse gas emissions, tonnes of CO2 equivalent", 1970)
_add("methane", "EN.GHG.CH4.MT.CE.AR5", "TOP 10 COUNTRIES BY", "METHANE EMISSIONS", "mt", "more methane (tonnes of CO2 equivalent)", "methane emissions",
     "methane emissions, tonnes of CO2 equivalent", 1970)
_add("n2o", "EN.GHG.N2O.MT.CE.AR5", "TOP 10 COUNTRIES BY", "NITROUS OXIDE EMISSIONS", "mt", "more nitrous oxide (tonnes of CO2 equivalent)",
     "nitrous oxide emissions", "nitrous oxide emissions, tonnes of CO2 equivalent", 1970)
_add("services", "NV.SRV.TOTL.CD", "TOP 10 BIGGEST", "SERVICE ECONOMIES", "usd", "more service-sector output", "service sector output",
     "services value added, current US dollars", 1978)
_add("industry", "NV.IND.TOTL.CD", "TOP 10 BIGGEST", "INDUSTRIAL ECONOMIES", "usd", "more industry output", "industry output",
     "industry value added, current US dollars", 1975)
_add("fdiin", "BX.KLT.DINV.CD.WD", "TOP 10 COUNTRIES THAT", "ATTRACT MOST INVESTMENT", "usd", "more foreign investment received", "foreign investment received",
     "foreign direct investment, net inflows, current US dollars", 1970)
_add("fdiout", "BM.KLT.DINV.CD.WD", "TOP 10 COUNTRIES THAT", "INVEST MOST ABROAD", "usd", "more investment abroad", "investment abroad",
     "foreign direct investment, net outflows, current US dollars", 1985)
_add("gdpppp", "NY.GDP.MKTP.PP.CD", "TOP 10 BIGGEST ECONOMIES", "BY BUYING POWER (PPP)", "usd", "a bigger economy by buying power", "economy size by buying power",
     "GDP, PPP, current international dollars", 1990)
_add("extdebt", "DT.DOD.DECT.CD", "TOP 10 COUNTRIES WITH", "THE MOST FOREIGN DEBT", "usd", "more foreign debt", "foreign debt",
     "external debt stocks of developing countries, current US dollars", 1975)
_add("debtservice", "DT.TDS.DECT.CD", "TOP 10 COUNTRIES THAT", "PAY MOST DEBT BACK", "usd", "more debt payments", "debt payments",
     "debt service on external debt of developing countries, current US dollars", 1976)
_add("hightech", "TX.VAL.TECH.CD", "TOP 10 BIGGEST", "HIGH-TECH EXPORTERS", "usd", "more high-tech exports", "high-tech exports",
     "high-technology exports, current US dollars", 2008)
_add("gdppc", "NY.GDP.PCAP.CD", "TOP 10 RICHEST COUNTRIES", "PER PERSON", "usdpc", "more income per person (US dollars)", "income per person",
     "GDP per capita, current US dollars", 1960)
_add("lifeexp", "SP.DYN.LE00.IN", "TOP 10 COUNTRIES WITH", "THE LONGEST LIFE", "dec1", "longer life (years)", "life expectancy",
     "life expectancy at birth, years", 1960)
_add("primary", "SE.PRM.ENRL", "TOP 10 COUNTRIES WITH MOST", "PRIMARY SCHOOL KIDS", "num", "more primary school students", "primary school students",
     "primary school enrollment", 1971)
_add("secondary", "SE.SEC.ENRL", "TOP 10 COUNTRIES WITH MOST", "HIGH SCHOOL STUDENTS", "num", "more secondary school students", "high school students",
     "secondary school enrollment", 1971)
_add("journals", "IP.JRN.ARTC.SC", "TOP 10 COUNTRIES BY", "SCIENCE ARTICLES", "num", "more science articles", "science articles",
     "scientific and technical journal articles", 1996)
_add("armsimp", "MS.MIL.MPRT.KD", "TOP 10 BIGGEST", "ARMS BUYERS", "num", "more weapons imports (SIPRI units)", "weapons imports",
     "arms imports, SIPRI trend indicator values", 1960)
_add("milpct", "MS.MIL.XPND.GD.ZS", "TOP 10 COUNTRIES THAT", "SPEND MOST ON ARMY (% GDP)", "pct", "a bigger share of income spent on the army", "army spending share",
     "military expenditure, percent of GDP", 1968)
_add("fertility", "SP.DYN.TFRT.IN", "TOP 10 COUNTRIES WITH", "MOST BABIES PER WOMAN", "dec1", "more babies per woman", "babies per woman",
     "fertility rate, births per woman", 1960)
_add("elecpc", "EG.USE.ELEC.KH.PC", "TOP 10 COUNTRIES BY", "ELECTRICITY PER PERSON", "num", "more electricity per person (kWh)", "electricity use per person",
     "electric power consumption per capita, kWh", 1990)
_add("co2pc", "EN.GHG.CO2.PC.CE.AR5", "TOP 10 COUNTRIES BY", "CO2 PER PERSON", "dec1", "more CO2 per person (tonnes)", "CO2 per person",
     "CO2 emissions per person, tonnes", 1970)
_add("healthpc", "SH.XPD.CHEX.PC.CD", "TOP 10 COUNTRIES BY", "HEALTH SPENDING PER PERSON", "usdpc", "more health spending per person (US dollars)",
     "health spending per person", "current health expenditure per capita, current US dollars", 2000)

# 2026-12-20: fresh topics (World Bank data to 2023/2024) because the older ones ran out or ended in 2021-2022
_add("gni", "NY.GNP.MKTP.CD", "TOP 10 BIGGEST", "NATIONAL INCOMES (GNI)", "usd", "more national income", "national income",
     "gross national income, current US dollars", 1962)
_add("savings", "NY.GNS.ICTR.CD", "TOP 10 COUNTRIES THAT", "SAVE THE MOST MONEY", "usd", "more savings", "national savings",
     "gross savings, current US dollars", 1970)
_add("govspend", "NE.CON.GOVT.CD", "TOP 10 BIGGEST", "GOVERNMENT SPENDERS", "usd", "more government spending", "government spending",
     "general government final consumption, current US dollars", 1970)
_add("merchexp", "TX.VAL.MRCH.CD.WT", "TOP 10 BIGGEST", "GOODS EXPORTERS", "usd", "more goods exports", "goods exports",
     "merchandise exports, current US dollars", 1960)
_add("merchimp", "TM.VAL.MRCH.CD.WT", "TOP 10 BIGGEST", "GOODS IMPORTERS", "usd", "more goods imports", "goods imports",
     "merchandise imports, current US dollars", 1960)
_add("female", "SP.POP.TOTL.FE.IN", "TOP 10 COUNTRIES WITH MOST", "WOMEN AND GIRLS", "count", "more women and girls", "women and girls",
     "female population", 1960)
_add("male", "SP.POP.TOTL.MA.IN", "TOP 10 COUNTRIES WITH MOST", "MEN AND BOYS", "count", "more men and boys", "men and boys",
     "male population", 1960)
_add("arable", "AG.LND.ARBL.HA", "TOP 10 COUNTRIES WITH THE MOST", "CROP LAND", "num", "more crop land (hectares)", "crop land",
     "arable land, hectares", 1961)
_add("gdpreal", "NY.GDP.MKTP.KD", "TOP 10 BIGGEST ECONOMIES", "AFTER INFLATION", "usd", "a bigger economy after inflation", "economy size after inflation",
     "GDP, constant 2015 US dollars", 1960)
_add("capital", "NE.GDI.TOTL.CD", "TOP 10 COUNTRIES THAT", "INVEST MOST AT HOME", "usd", "more investment at home", "investment at home",
     "gross capital formation, current US dollars", 1970)
_add("totalspend", "NE.CON.TOTL.CD", "TOP 10 BIGGEST", "SPENDING COUNTRIES", "usd", "more total spending", "total spending",
     "final consumption expenditure, current US dollars", 1970)


TARGET = 85.0  # seconds of race motion (+6.8 s tail = ~92 s). Owner's rule (2026-11-21): every video is at least 90 s and max 2 min
CAP_GAP_S = 4.4  # at least this many seconds between two captions (reading time)


def build(slug, target=TARGET):
    spec = BANK[slug]
    path = os.path.join(RT.SER, slug + ".json")
    if not os.path.exists(path) or os.environ.get("REFRESH"):
        RT.INDICATORS[slug] = spec["ind"]
        RT.fetch(slug)
    ds = RT.DS(slug)
    # usable range: from the first year >= min_y with >= 100 countries, to the last year with >= 100 countries
    cnt = {y: sum(1 for s in ds.d.values() if s.get(y)) for y in range(1960, 2027)}
    ok = [y for y in cnt if cnt[y] >= 80 and y >= spec["min_y"]]
    y0, y1 = ok[0], ok[-1]
    assert y1 - y0 >= 15, "too few years"
    ds.y0, ds.y1, ds.years = y0, y1, list(range(y0, y1 + 1))
    ds.cache = {}
    # the last year must be complete: every Top-10 country of the year before must have data (the newest year is often partial)
    ytop = y1
    while y1 > y0 + 15 and not all(ds.d.get(k, {}).get(y1) for k in set(ds.order(y1 - 1)[:10]) | set(ds.order(max(y0, y1 - 5))[:10])):
        y1 -= 1
        assert ytop - y1 <= 8, "latest years incomplete"
    ds.y1, ds.years = y1, list(range(y0, y1 + 1))
    ds.cache = {}
    r, n, v = ds.rank, ds.name, ds.v
    F = fmt_fn(spec["fmt"])
    top = lambda y, i: ds.order(y)[i]  # noqa

    cands = []  # (priority, year, text, pill)
    # a) leader changes that last
    seen = set()

    def stable(a, b, y):  # a stays ahead of b for the next 6 years (or to the end) and the pair is new
        if (a, b) in seen or (b, a) in seen:
            return False
        if all((v(a, yy) or 0) > (v(b, yy) or 0) for yy in range(y, min(y + 6, y1) + 1)):
            seen.add((a, b))
            return True
        return False

    for y in ds.years[1:]:
        a, b = top(y, 0), top(y - 1, 0)
        if a != b and stable(a, b, y):
            cands.append((1, y, f"{y}: {n(a)} passes {n(b)} and becomes number one!", f"{n(a).upper()} PASSES {n(b).upper()}: #1!"))
    # b) passes at ranks 2-3 that last >= 4 years
    for y in ds.years[1:]:
        for k in (1, 2):
            a = top(y, k)
            b = top(y - 1, k)
            if a != b and r(a, y - 1) == k + 2 and r(b, y) == k + 2 and stable(a, b, y):
                cands.append((2, y, f"{y}: {n(a)} passes {n(b)} and becomes #{k + 1}.", f"{n(a).upper()} PASSES {n(b).upper()}: #{k + 1}"))
    # c) Pakistan (highlight)
    if ds.top10_years(HL):
        yin = ds.top10_years(HL)[0]
        if yin > y0 + 2 and (r(HL, yin - 1) or 99) == 11 and all(r(HL, yy) <= 10 for yy in range(yin, min(yin + 3, y1 + 1))):
            cands.append((1, yin, f"{yin}: Pakistan enters the Top 10 for the first time.", "PAKISTAN ENTERS TOP 10"))
        best = min(r(HL, y) for y in ds.years if r(HL, y))
        yb = next(y for y in ds.years if r(HL, y) == best)
        if best < 8 and yb > y0 + 2 and r(HL, yb - 1) == best + 1:
            cands.append((1, yb, f"{yb}: Pakistan reaches #{best}, its best rank.", f"PAKISTAN: #{best}"))
    # d) leader growth
    lead_end = top(y1, 0)
    if v(lead_end, y0) > 0:
        g = v(lead_end, y1) / v(lead_end, y0)
        if g > 3:
            cands.append((3, int(y0 + 0.62 * (y1 - y0)), f"Since {y0}, {n(lead_end)} grew {g:,.0f} times: from {F(v(lead_end, y0))} to {F(v(lead_end, y1))}.", None))
    # e) snapshots
    for yy in range(y0 + 10, y1 - 4, 10):
        yy = yy - yy % 5
        a, b, c = top(yy, 0), top(yy, 1), top(yy, 2)
        cands.append((4, yy, f"In {yy}: {n(a)} {F(v(a, yy))}, {n(b)} {F(v(b, yy))}, {n(c)} {F(v(c, yy))}.", None))

    chosen, pills = [], []
    GAP = max(3.0, (y1 - y0) / target * CAP_GAP_S)
    for pr, y, text, pill in sorted(cands, key=lambda c: (c[0], c[1])):
        if y < y0 + 5.5 * (y1 - y0) / target or y > y1 - 3:
            continue
        if all(abs(y - c[1]) >= GAP for c in chosen):
            chosen.append((pr, y, text, pill))
    chosen.sort(key=lambda c: c[1])
    caps = [dict(at=y0, text=f"In {y0}, {n(top(y0, 0))} is number one with {F(v(top(y0, 0), y0))}. {n(top(y0, 1))} is second."),
            dict(at=y0 + 3.0 * (y1 - y0) / target, text=f"Each bar is a country. A longer bar means {ds_more(spec)}.")]
    for pr, y, text, pill in chosen:
        caps.append(dict(at=y, text=text))
        if pill:
            pills.append(dict(at=y, dur=3.8, text=pill))
    a, b = top(y1, 0), top(y1, 1)
    hl_rank = r(HL, y1)
    tail = [dict(at={"tail": 0.4}, text=f"{y1}: {n(a)} {F(v(a, y1))}, {n(b)} {F(v(b, y1))}." + (f" Pakistan is #{hl_rank} with {F(v(HL, y1))}." if hl_rank else "")),
            dict(at={"tail": 3.4}, text="Save this and share it with a friend. Which country surprised you? Comment below.")]
    if hl_rank:
        pills.append(dict(at={"tail": 0.4}, dur=3.0, text=f"PAKISTAN IS #{hl_rank} TODAY"))
    # hook in the first seconds: a question people want to answer (and answer in the comments)
    pills.insert(0, dict(at=y0, dur=3.4, text=(f"WHERE WILL PAKISTAN RANK IN {y1}?" if hl_rank else f"CAN YOU GUESS THE #1 IN {y1}?")))
    ev_years = [p["at"] for p in pills if not isinstance(p["at"], dict) and p["at"] != y0] or [int((y0 + y1) / 2)]
    hits = pick_hits(ev_years, y0, y1)
    ents = ds.ever()
    cfg = dict(slug=slug, years=ds.years, entities=[{"iso": c, "name": n(c)} for c in ents],
               series={c: [v(c, y) for y in ds.years] for c in ents}, title1=spec["t1"], title2=f"{spec['t2']} {y0}-{y1}" if len(spec["t2"]) < 20 else spec["t2"],
               fmt=spec["fmt"], captions=caps + tail, pills=pills, hits=hits, highlight=HL, tail=6.8,
               source=f"Data: World Bank, {spec['src']}, {y0} to {y1} (updated {ds.updated}). Flags: Wikipedia.",
               seg=pace_for(ev_years, y0, y1, target), built=__import__("time").strftime("%Y-%m-%d %H:%M"), updated=ds.updated,
               meta=dict(what=spec["what"], y0=y0, y1=y1, leader=n(a), second=n(b), hl_rank=hl_rank, hl_value=v(HL, y1)))
    os.makedirs(RT.OUT, exist_ok=True)
    json.dump(cfg, open(os.path.join(RT.OUT, slug + ".json"), "w", encoding="utf-8"), ensure_ascii=False)
    return cfg


def ds_more(spec):
    return spec["more"]


def fmt_fn(kind):
    """numbers are always written in full (never 1.2 billion / 1.2B)"""
    def f(x):
        if kind == "usd" or kind == "usdpc":
            return f"${x:,.0f}"
        if kind == "mt":  # series are in million tonnes
            return f"{x * 1e6:,.0f} tonnes"
        if kind == "dec1":
            return f"{x:.1f}"
        if kind == "dec2":
            return f"{x:.2f}"
        if kind == "pct":
            return f"{x:.1f}%"
        return f"{x:,.0f}"  # count / num
    return f


def pick_hits(evs, y0, y1):
    goal = [y0 + f * (y1 - y0) for f in (0.15, 0.40, 0.65, 0.85)]
    out = []
    for g in goal:
        c = min(evs, key=lambda e: abs(e - g))
        if c not in out:
            out.append(c)
    for g in goal:  # fill up to 4 distinct hits with plain years
        if len(out) >= 4:
            break
        yy = int(round(g))
        if yy not in out:
            out.append(yy)
    return sorted(out)[:4]


def pace_for(events, y0, y1, target, slow_ratio=0.65, lead=1.0, lag=2.0):
    zones = sorted((max(y0, e - lead), min(y1, e + lag)) for e in events)
    merged = []
    for a, b in zones:
        if merged and a <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], b)
        else:
            merged.append([a, b])
    Z = sum(b - a for a, b in merged)
    fast = min(2.4, max(0.08, ((y1 - y0 - Z) + Z / slow_ratio) / target))
    slow = fast * slow_ratio
    segs, cur = [], float(y0)
    if merged and merged[0][0] > y0 + 2.0:
        segs.append([2.0, slow])
        cur = y0 + 2.0
    for a, b in merged:
        if a > cur:
            segs.append([a - y0, fast])
            cur = a
        if b > cur:
            segs.append([b - y0, slow])
            cur = b
    if cur < y1:
        segs.append([y1 - y0, fast])
    return segs


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "list"
    if cmd == "list":
        for k, s in BANK.items():
            print(k, s.get("ind", "(built by race_topics.py)"), "-", s.get("what", ""))
    else:
        for slug in sys.argv[2:]:
            c = build(slug)
            print("==", slug, c["years"][0], "-", c["years"][-1], len(c["entities"]), "entities; hits", c["hits"])
            for x in c["captions"]:
                print("   cap", x["at"], x["text"])
            for x in c["pills"]:
                print("   pill", x["at"], x["text"])
