from concurrent.futures import ThreadPoolExecutor
import argparse
import json
import requests

Prices_API_URL = "https://prices.runescape.wiki/api/v1/osrs/latest"
Player_API_URL = "https://secure.runescape.com/m=hiscore_oldschool/index_lite.json"
Methods_json_URL = "https://raw.githubusercontent.com/lorider93p/OSRS_AFK_Finder/refs/heads/main/methods.json"
user_data = {"player": "Zezima"}
headers = {
    "User-Agent": "OSRS AFK Finder",
    "From": "https://github.com/lorider93p",
}

TAX_EXEMPT_IDS = {"8007", "8013", "2552", "8008", "28790", "3853", "8009", "28824", "8010", "8011", "361", "315", "329", "351", "2327", "355", "379", "347", "2142", "2140", "1891", "2309", "365", "808", "886", "558", "807", "884", "806", "882"}
CATEGORY_ALIASES = {"co": "collecting", "collect": "collecting", "collecting": "collecting", "cr": "crafting", "craft": "crafting", "crafting": "crafting", "d": "decanting", "decant": "decanting", "decanting": "decanting", "e": "enchanting", "enchant": "enchanting", "enchanting": "enchanting", "f": "fletching", "fletch": "fletching", "fletching": "fletching", "herb": "Mixing", "herblore": "Mixing", "m": "Making", "make": "Making", "Making": "Making", "s": "smithing", "smith": "smithing", "smithing": "smithing"}

def fetch_json(session, url, params=None):
    res = session.get(url, params=params, timeout=10)
    res.raise_for_status()
    return res.json()

with requests.Session() as session:
    session.headers.update(headers)
    with ThreadPoolExecutor(max_workers=3) as executor:
        prices_future = executor.submit(fetch_json, session, Prices_API_URL)
        player_future = executor.submit(
            fetch_json, session, Player_API_URL, user_data
        )
        methods_future = executor.submit(fetch_json, session, Methods_json_URL)

        prices = prices_future.result().get("data", {})
        player = player_future.result()
        afk_methods = methods_future.result()


def get_prices(item_id):
    item_data = prices.get(item_id, {})
    return {
        "high": item_data.get("high") or 0,
        "low": item_data.get("low") or 0,
    }


def calculate_net_revenue(products):
    net_revenue = 0
    for item_id, qty in products.items():
        sell_price = get_prices(item_id)["low"]
        if str(item_id) in TAX_EXEMPT_IDS:
            tax_per_item = 0
        else:
            # 2% tax rounded down per item (// 50), capped at 5,000,000 GP
            tax_per_item = min(sell_price // 50, 5_000_000)

        net_revenue += qty * (sell_price - tax_per_item)
    return net_revenue


def evaluate_profits(methods, show_all=False, include=None, exclude=None):
    include_prefixes = tuple(c.lower() for c in (include or []))
    exclude_prefixes = tuple(c.lower() for c in (exclude or []))

    results = []

    for m in methods:
        method_name = m["method"]
        method_lower = method_name.lower()

        # Skip excluded or non-included skills BEFORE calculating profit
        if exclude_prefixes and method_lower.startswith(exclude_prefixes):
            continue
        if include_prefixes and not method_lower.startswith(include_prefixes):
            continue

        # Calculate Cost and After-Tax Revenue
        total_revenue = calculate_net_revenue(m["product"])
        total_cost = sum(
            qty * get_prices(item_id)["high"]
            for item_id, qty in m["materials"].items()
        )
        profit = total_revenue - total_cost
        time = int(m.get("time", {}).get("ticks", 0))
        gpsec = profit // time if time > 0 else 0

        results.append({
            "method": method_name,
            "revenue": total_revenue,
            "cost": total_cost,
            "profit": profit,
            "time": time,
            "gpsec": gpsec,
        })

    if not results:
        print("No methods matched your filter criteria.")
        return

    # Sort from highest profit per second to lowest
    results.sort(key=lambda x: x["gpsec"], reverse=True)

    if show_all:
        print(
            f"{'Method':<35} | {'Cost':>8} | {'Net Rev':>8} | {'Profit':>8} |"
            f" {'Sec/Inv':>8} | {'GP/Sec':>9}"
        )
        print("#" * 91)
        for r in results:
            print(
                f"{r['method']:<35} | {r['cost']:>8} | {r['revenue']:>8} |"
                f" {r['profit']:>8} | {r['time']:>8} | {r['gpsec']:>9}"
            )
    else:
        top = results[0]
        print(
            f"Most Profitable: {top['method']} | Cost: {top['cost']} | Net"
            f" Revenue: {top['revenue']} | Profit: {top['profit']} | GP/Second:"
            f" {top['gpsec']}"
        )


def parse_category(value):
    val = value.lower()
    if val in CATEGORY_ALIASES:
        return CATEGORY_ALIASES[val]
    valid = ", ".join(sorted(set(CATEGORY_ALIASES.keys())))
    raise argparse.ArgumentTypeError(
        f"Invalid category '{value}'. Choose from: {valid}"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Calculate OSRS AFK money-making profits."
    )
    parser.add_argument(
        "-a",
        "--all",
        action="store_true",
        help="Show all methods sorted by profit instead of only the top method.",
    )
    parser.add_argument(
        "-i",
        "--include",
        nargs="+",
        type=parse_category,
        default=[],
        help="Include categories or aliases (e.g., cra, d, e, f, herb, s).",
    )
    parser.add_argument(
        "-e",
        "--exclude",
        nargs="+",
        type=parse_category,
        default=[],
        help="Exclude categories or aliases (e.g., cra, d, e, f, herb, s).",
    )
    args = parser.parse_args()

    evaluate_profits(
        afk_methods,
        show_all=args.all,
        include=args.include,
        exclude=args.exclude,
    )
