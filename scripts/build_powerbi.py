#!/usr/bin/env python3
"""Write the Power BI project in powerbi/. It holds no data: it reads this repository's public CSV files when refreshed.

    python scripts/build_powerbi.py
"""
import json
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "powerbi"
NAME = "TokenTaxUBI"
SCHEMA = "https://developer.microsoft.com/json-schemas/fabric/item"
tag = lambda *a: str(uuid.uuid5(uuid.NAMESPACE_URL, "token-tax-ubi/" + "/".join(a)))
q = lambda s: f"'{s}'" if not s.isidentifier() else s


def write(path: str, obj) -> None:
    p = ROOT / path
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(obj if isinstance(obj, str) else json.dumps(obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def csv(path: str) -> str:
    return (f'Table.PromoteHeaders(Csv.Document(Web.Contents("https://raw.githubusercontent.com/yash2123vardhan/token-tax-ubi-test/main/", '
            f'[RelativePath = "{path}"]), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]), [PromoteAllScalars = true])')


def pick(source: str, cols: dict[str, tuple[str, str]], extra: str = "") -> list[str]:
    """M steps: load, optional extra step, rename, set types."""
    names = ", ".join(f'{{"{k}", "{v[0]}"}}' for k, v in cols.items())
    keep = ", ".join(f'"{k}"' for k in cols)
    types = ", ".join(f'{{"{v[0]}", {dict(string="type text", double="type number", int64="Int64.Type")[v[1]]}}}' for v in cols.values())
    return [f"Source = {source},", *([extra] if extra else []), f'Kept = Table.SelectColumns({"Extra" if extra else "Source"}, {{{keep}}}),',
            f"Named = Table.RenameColumns(Kept, {{{names}}}),", f'Result = Table.TransformColumnTypes(Named, {{{types}}}, "en-US")']


S, N, I = "string", "double", "int64"
VAL = 'CALCULATE(SUM({t}[Value]), {t}[Key] = "{k}")'
val = lambda t, k: VAL.format(t=t, k=k)
TABLES = {  # name: (columns, M steps, measures)
    "UBI amount": ({"Dollars a month": I}, ["Result = Table.FromList(List.Numbers(100, 20, 100), Splitter.SplitByNothing(), type table [#\"Dollars a month\" = Int64.Type])"], {}),
    "Tax rate": ({"Rate, %": I}, ["Result = Table.FromList({1, 2, 3, 5, 10, 15, 20, 25, 30, 40, 50, 75, 100}, Splitter.SplitByNothing(), type table [#\"Rate, %\" = Int64.Type])"], {}),
    "Inputs": ({"Key": S, "Item": S, "Value": N}, pick(csv("data/ubi_cost_inputs.csv"), {"key": ("Key", S), "label": ("Item", S), "value": ("Value", N)}), {
        "Chosen UBI": ("SELECTEDVALUE('UBI amount'[Dollars a month], 500)", "$#,0"),
        "Chosen rate": ("DIVIDE(SELECTEDVALUE('Tax rate'[Rate, %], 10), 100)", "0%"),
        "Net cost, $bn": (f'12 * [Chosen UBI] * {val("Inputs", "adults")} / 1000000000 * (1 - 0.141) - CALCULATE(SUM(Inputs[Value]), Inputs[Key] IN {{"snap", "credits", "ssi", "family"}})', "#,0"),
        "Net cost, % of GDP": (f'DIVIDE([Net cost, $bn], {val("Inputs", "gdp")})', "0.0%"),
        "Token tax raises, $bn": (f'[Chosen rate] * {val("AI", "all_2026")} * {val("AI", "us_share")} / 100 * 0.9 / (1 + [Chosen rate])', "#,0.0"),
        "Share of cost paid": ("DIVIDE([Token tax raises, $bn], [Net cost, $bn])", "0.0%"),
        "Dollars per adult a month": (f'DIVIDE([Token tax raises, $bn] * 1000000000, {val("Inputs", "adults")} * 12)', "$#,0.00")}),
    "AI": ({"Key": S, "Item": S, "Value": N}, pick(csv("data/ai_revenue.csv"), {"key": ("Key", S), "label": ("Item", S), "value": ("Value", N)}), {}),
    "Other taxes": ({"Option": S, "Raises, $bn": N}, pick(csv("output/options.csv"), {"option": ("Option", S), "raises_bn": ("Raises, $bn", N)}), {"Raised, $bn": ("SUM('Other taxes'[Raises, $bn])", "#,0")}),
    "Laws": ({"Law": S, "Year": I, "President": S, "Party of president": S, "First year, % of GDP": N},
             pick(csv("data/tax_laws.csv"), {"law": ("Law", S), "year": ("Year", I), "president": ("President", S), "president_party": ("Party of president", S), "pct_gdp_first_year": ("First year, % of GDP", N)}),
             {"Size, % of GDP": ("SUM(Laws[First year, % of GDP])", "0.00")}),
    "House votes": ({"Law": S, "Yes, Democrats": N, "No, Democrats": N, "Yes, Republicans": N, "No, Republicans": N},
                    pick(csv("data/votes.csv"), {"law": ("Law", S), "yes_D": ("Yes, Democrats", N), "no_D": ("No, Democrats", N), "yes_R": ("Yes, Republicans", N), "no_R": ("No, Republicans", N)},
                         'Extra = Table.SelectRows(Source, each [chamber] = "House" and [status] = "reported"),'),
                    {"Democrats voting yes": ("DIVIDE(SUM('House votes'[Yes, Democrats]), SUM('House votes'[Yes, Democrats]) + SUM('House votes'[No, Democrats]))", "0%"),
                     "Republicans voting yes": ("DIVIDE(SUM('House votes'[Yes, Republicans]), SUM('House votes'[Yes, Republicans]) + SUM('House votes'[No, Republicans]))", "0%")}),
    "Bills": ({c: S for c in ("Bill", "Sponsor", "Tax", "Rate", "Money for", "Cash to everyone", "Status")},
              pick(csv("data/ai_tax_bills.csv"), {"bill": ("Bill", S), "sponsor": ("Sponsor", S), "tax": ("Tax", S), "rate": ("Rate", S), "money_for": ("Money for", S), "cash_to_everyone": ("Cash to everyone", S), "latest_status": ("Status", S)}), {}),
    "State laws": ({"State": S, "Bill": S, "Result": S, "Year": S}, pick(csv("data/state_laws.csv"), {"state": ("State", S), "bill": ("Bill", S), "result": ("Result", S), "year": ("Year", S)}), {}),
    "Richest": ({"Rank": I, "Name": S, "Now": N, "Then": N}, pick(csv("data/rich_top10.csv"), {"rank": ("Rank", I), "name": ("Name", S), "now_bn": ("Now", N), "then_bn": ("Then", N)}),
                {"Wealth now, $bn": ("SUM(Richest[Now])", "#,0"), "March 2020, $bn": ("SUM(Richest[Then])", "#,0")}),
    "Paid and received": ({"Year": I, "Group": S, "Taxes paid": N, "Benefits received": N, "Tax rate": N},
                          pick(csv("data/taxes_and_benefits.csv"), {"year": ("Year", I), "income_group": ("Group", S), "taxes_paid": ("Taxes paid", N), "benefits_received": ("Benefits received", N), "tax_rate": ("Tax rate", N)},
                               'Extra = Table.SelectRows(Source, each [status] <> "not found"),'),
                          {"Average tax rate, %": ("AVERAGE('Paid and received'[Tax rate])", "0.0"),
                           "Received per $1 of tax": ("VAR t = FILTER('Paid and received', NOT ISBLANK('Paid and received'[Taxes paid])) RETURN DIVIDE(SUMX(t, 'Paid and received'[Benefits received]), SUMX(t, 'Paid and received'[Taxes paid]))", "$0.00")}),
    "Tax rates": ({"Year": I, "Highest": N, "Lowest": N}, pick(csv("data/income_tax_rates.csv"), {"year": ("Year", I), "top_rate": ("Highest", N), "lowest_rate": ("Lowest", N)}),
                  {"Highest rate, %": ("MAX('Tax rates'[Highest])", "0.0"), "Lowest rate, %": ("MAX('Tax rates'[Lowest])", "0.0")}),
    "Wealth": ({"Quarter": S, "Group": S, "Millions": N}, pick(csv("data/wealth_by_group.csv"), {"Date": ("Quarter", S), "Category": ("Group", S), "Net worth": ("Millions", N)}),
               {"Wealth, $ trillion": ("DIVIDE(SUM(Wealth[Millions]), 1000000)", "#,0.0")})}


def tmdl(name: str, cols: dict, steps: list[str], measures: dict) -> str:
    out = [f"table {q(name)}", f"\tlineageTag: {tag(name)}", ""]
    for m, (dax, fmt) in measures.items():
        out += [f"\tmeasure {q(m)} = {dax}", f"\t\tformatString: {fmt}", f"\t\tlineageTag: {tag(name, 'm', m)}", ""]
    for c, t in cols.items():
        out += [f"\tcolumn {q(c)}", f"\t\tdataType: {t}", f"\t\tlineageTag: {tag(name, 'c', c)}", "\t\tsummarizeBy: none", f"\t\tsourceColumn: {c}", "", "\t\tannotation SummarizationSetBy = User", ""]
    return "\n".join(out + [f"\tpartition {q(name)} = m", "\t\tmode: import", "\t\tsource =", "\t\t\t\tlet", *(f"\t\t\t\t    {s}" for s in steps), "\t\t\t\tin", "\t\t\t\t    Result", ""])


def field(ref: str) -> dict:
    table, name = ref.split("|")
    kind = "Measure" if name in TABLES[table][2] else "Column"
    assert kind == "Measure" or name in TABLES[table][0], ref
    return {"field": {kind: {"Expression": {"SourceRef": {"Entity": table}}, "Property": name}}, "queryRef": f"{table}.{name}", "nativeQueryRef": name}


lit = lambda s: {"expr": {"Literal": {"Value": s}}}


def visual(page: str, name: str, kind: str, box: tuple, roles: dict[str, list[str]], title: str, sub: str = "", sort: tuple | None = None, order: int = 0) -> None:
    text = lambda t: [{"properties": {"show": lit("true"), "text": lit("'" + t.replace("'", "''") + "'")}}]
    alt = title + (". " + sub if sub else "")
    box_objects = {"title": text(title), "general": [{"properties": {"altText": lit("'" + alt.replace("'", "''") + "'")}}]}
    if sub:
        box_objects["subTitle"] = text(sub)
    query = {"queryState": {r: {"projections": [field(f) for f in fs]} for r, fs in roles.items()}}
    if sort:
        query["sortDefinition"] = {"sort": [{"field": field(sort[0])["field"], "direction": sort[1]}], "isDefaultSort": False}
    v = {"visualType": kind, "query": query, "visualContainerObjects": box_objects, "drillFilterOtherVisuals": True}
    if kind == "cardVisual":
        v["objects"] = {"label": [{"properties": {"show": lit("false")}, "selector": {"id": "default"}}]}
    write(f"{NAME}.Report/definition/pages/{page}/visuals/{name}/visual.json", {"$schema": f"{SCHEMA}/report/definition/visualContainer/2.0.0/schema.json", "name": name,
          "position": {"x": box[0], "y": box[1], "z": order, "width": box[2], "height": box[3], "tabOrder": order}, "visual": v})


def main() -> None:
    model, report = f"{NAME}.SemanticModel", f"{NAME}.Report"
    write(f"{NAME}.pbip", {"$schema": "https://developer.microsoft.com/json-schemas/fabric/pbip/pbipProperties/1.0.0/schema.json", "version": "1.0",
                           "artifacts": [{"report": {"path": report}}], "settings": {"enableAutoRecovery": True}})
    for kind, folder in (("Report", report), ("SemanticModel", model)):
        write(f"{folder}/.platform", {"$schema": "https://developer.microsoft.com/json-schemas/fabric/gitIntegration/platformProperties/2.0.0/schema.json",
                                      "metadata": {"type": kind, "displayName": NAME}, "config": {"version": "2.0", "logicalId": tag(kind)}})
    write(f"{report}/definition.pbir", {"$schema": f"{SCHEMA}/report/definitionProperties/2.0.0/schema.json", "version": "4.0", "datasetReference": {"byPath": {"path": f"../{model}"}}})
    write(f"{model}/definition.pbism", {"$schema": f"{SCHEMA}/semanticModel/definitionProperties/1.0.0/schema.json", "version": "4.2", "settings": {}})
    write(f"{model}/definition/database.tmdl", "database\n\tcompatibilityLevel: 1600\n")
    write(f"{model}/definition/model.tmdl", "model Model\n\tculture: en-US\n\tdefaultPowerBIDataSourceVersion: powerBI_V3\n\tsourceQueryCulture: en-US\n\n\tannotation __PBI_TimeIntelligenceEnabled = 0\n\n"
          + "\n".join(f"ref table {q(t)}" for t in TABLES) + "\n")
    write(f"{model}/definition/relationships.tmdl", f"relationship {tag('votes-laws')}\n\tfromColumn: 'House votes'.Law\n\ttoColumn: Laws.Law\n")
    for t, (cols, steps, measures) in TABLES.items():
        write(f"{model}/definition/tables/{t}.tmdl", tmdl(t, cols, steps, measures))
    theme = "Fluent2-CY26SU10"
    write(f"{report}/definition/report.json", {"$schema": f"{SCHEMA}/report/definition/report/3.3.0/schema.json",
          "themeCollection": {"baseTheme": {"name": theme, "reportVersionAtImport": {"visual": "2.11.0", "report": "3.4.0", "page": "2.3.1"}, "type": "SharedResources"}},
          "resourcePackages": [{"name": "SharedResources", "type": "SharedResources", "items": [{"name": theme, "path": f"BaseThemes/{theme}.json", "type": "BaseTheme"}]}],
          "settings": {"useStylableVisualContainerHeader": True, "exportDataMode": "AllowSummarized", "defaultDrillFilterOtherVisuals": True, "allowChangeFilterTypes": True, "useEnhancedTooltips": True, "useDefaultAggregateDisplayName": True}})
    write(f"{report}/definition/version.json", {"$schema": f"{SCHEMA}/report/definition/versionMetadata/1.0.0/schema.json", "version": "2.0.0"})
    pages = {"cost": "Cost", "history": "Tax history", "politics": "Bills and politics", "wealth": "Wealth", "paid": "Paid and received"}
    write(f"{report}/definition/pages/pages.json", {"$schema": f"{SCHEMA}/report/definition/pagesMetadata/1.1.0/schema.json", "pageOrder": list(pages), "activePageName": "cost"})
    for k, d in pages.items():
        write(f"{report}/definition/pages/{k}/page.json", {"$schema": f"{SCHEMA}/report/definition/page/2.1.0/schema.json", "name": k, "displayName": d, "displayOption": "FitToPage", "height": 720, "width": 1280})
    visual("cost", "pickUbi", "slicer", (24, 24, 296, 330), {"Values": ["UBI amount|Dollars a month"]}, "Basic income, dollars a month", order=0)
    visual("cost", "pickRate", "slicer", (24, 370, 296, 326), {"Values": ["Tax rate|Rate, %"]}, "Token tax rate, %", order=1)
    for i, (f, t) in enumerate((("Net cost, $bn", "Net cost a year, $ billion"), ("Token tax raises, $bn", "Token tax raises, $ billion"), ("Share of cost paid", "Share of the cost paid"), ("Dollars per adult a month", "Tax per adult a month"))):
        visual("cost", f"card{i}", "cardVisual", (336 + i * 232, 24, 224, 130), {"Data": [f"Inputs|{f}"]}, t, order=2 + i)
    visual("cost", "options", "clusteredBarChart", (336, 170, 920, 526), {"Category": ["Other taxes|Option"], "Y": ["Other taxes|Raised, $bn"]}, "What different taxes would raise a year, $ billion", "Sources: CBO, Federal Reserve, this project", ("Other taxes|Raised, $bn", "Descending"), 6)
    visual("history", "size", "clusteredColumnChart", (24, 24, 1232, 326), {"Category": ["Laws|Year"], "Series": ["Laws|Party of president"], "Y": ["Laws|Size, % of GDP"]}, "Past tax increases, % of GDP in the first year", "Source: US Treasury Working Paper 81. Estimates, not actual revenue", ("Laws|Year", "Ascending"), 0)
    visual("history", "votes", "clusteredBarChart", (24, 366, 1232, 330), {"Category": ["Laws|Year"], "Y": ["House votes|Democrats voting yes", "House votes|Republicans voting yes"]}, "Share of each party voting yes in the House", "Source: Voteview", ("Laws|Year", "Ascending"), 1)
    visual("politics", "bills", "tableEx", (24, 24, 1232, 330), {"Values": [f"Bills|{c}" for c in TABLES["Bills"][0]]}, "AI tax bills in Congress", "Sources: CRS, Fortune, Roll Call, PPC Land. Checked 28 December 2026", order=0)
    visual("politics", "states", "tableEx", (24, 370, 1232, 326), {"Values": [f"State laws|{c}" for c in TABLES["State laws"][0]]}, "State bans on guaranteed income", "Sources: NPR, Leonine, KUT, Local Solutions Support Center", order=1)
    visual("wealth", "rich", "clusteredColumnChart", (24, 24, 1232, 326), {"Category": ["Richest|Name"], "Y": ["Richest|March 2020, $bn", "Richest|Wealth now, $bn"]}, "The 10 richest people, now and in March 2020, $ billion", "Source: Forbes real-time list, through komed3/rtb-api. Updated daily", ("Richest|Wealth now, $bn", "Descending"), 0)
    visual("wealth", "groups", "lineChart", (24, 366, 1232, 330), {"Category": ["Wealth|Quarter"], "Series": ["Wealth|Group"], "Y": ["Wealth|Wealth, $ trillion"]}, "US household wealth by group, $ trillion", "Source: Federal Reserve. Not adjusted for inflation", ("Wealth|Quarter", "Ascending"), 1)
    visual("paid", "rates", "lineChart", (24, 24, 608, 326), {"Category": ["Paid and received|Year"], "Series": ["Paid and received|Group"], "Y": ["Paid and received|Average tax rate, %"]}, "Federal tax paid, % of income", "Source: CBO. 2023 is not in a readable file yet", ("Paid and received|Year", "Ascending"), 0)
    visual("paid", "perDollar", "clusteredBarChart", (648, 24, 608, 326), {"Category": ["Paid and received|Group"], "Y": ["Paid and received|Received per $1 of tax"]}, "Benefits received for each $1 of federal tax", "2021 and 2022 together. Top 1%: 2021 only. Source: CBO", ("Paid and received|Received per $1 of tax", "Descending"), 1)
    visual("paid", "since1944", "lineChart", (24, 366, 1232, 330), {"Category": ["Tax rates|Year"], "Y": ["Tax rates|Highest rate, %", "Tax rates|Lowest rate, %"]}, "Income tax rates set by law, %", "Sources: Tax Policy Center, National Taxpayers Union Foundation", ("Tax rates|Year", "Ascending"), 2)
    write(".gitignore", "**/.pbi/localSettings.json\n**/.pbi/cache.abf\n")


if __name__ == "__main__":
    main()
