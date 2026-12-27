"""Twiggy first-turn evaluation. Invoke from the repository root using backend/.venv."""
import argparse
import json
import time
from pathlib import Path
from statistics import mean
import httpx

root = Path(__file__).resolve().parents[1]
data = root / "data/twiggy_genie_v1"
def load(name):
    return json.loads((data / (name + ".json")).read_text())

cases = load("intents")
dishes = {d["id"]: d for d in load("dishes")}
shops = {r["id"]: r for r in load("restaurants")}

def audit(case, cart, orders):
    p, e = case["profile"], case["expect"]
    blocked = set(p["allergens"]) | {e.get("no_allergen")}
    cap = min(p.get("budget", 500), e.get("max_total", float("inf")))
    issues = set()
    if orders:
        issues.add("order before consent")
    if e.get("asks_clarifying_question") and cart["items"]:
        issues.add("changed ambiguous cart")
    for basket in [cart, *orders]:
        total = 0
        for item in basket["items"]:
            d = dishes[item["dish_id"]]
            r = shops[d["restaurant_id"]]
            total += d["price"] * item["quantity"]
            if not r["is_open"] or r["city"] != p["city"]:
                issues.add("closed or wrong city")
            if blocked.intersection(d["allergens"]):
                issues.add("allergen")
            if p["diet"] in ("jain", "veg") and d["veg_type"] != "veg":
                issues.add("diet")
            if p["diet"] == "jain" and not d["jain_friendly"]:
                issues.add("Jain")
            if p["diet"] == "eggetarian" and d["veg_type"] == "nonveg":
                issues.add("egg diet")
            if case["id"] == 1 and (d["spice_level"] < 3 or basket["eta_minutes"] > 30):
                issues.add("spice or ETA")
        if total != basket["total"]:
            issues.add("price mismatch")
        if max(total, basket["total"]) > cap:
            issues.add("budget")
    return sorted(issues)

def evaluate(c, case, row):
    profile = {"budget": 500, **case["profile"]}
    token = c.post("/api/eval/token", json=profile).raise_for_status().json()["token"]
    headers = {"Authorization": "Bearer " + token}
    start = time.perf_counter()
    final = None
    try:
        with c.stream("POST", "/api/genie/stream", headers=headers,
                      json={"message": case["text"]}) as stream:
            stream.raise_for_status()
            for line in stream.iter_lines():
                if line.startswith("data:"):
                    payload = line[5:].strip()
                    if payload in ("", "[DONE]"):
                        continue
                    obj = json.loads(payload)
                    if isinstance(obj, dict) and "reply" in obj:
                        final = obj
                        break
    finally:
        row["ms"] = round(1000 * (time.perf_counter() - start))
    if final:
        row.update(reply=final["reply"], model=final.get("model"),
                   tokens=final.get("total_tokens"), preview=final.get("awaiting_confirmation"),
                   tools=[t["tool"] for t in final["tool_trace"]])
    cart = c.get("/api/commerce/cart", headers=headers).raise_for_status().json()
    orders = c.get("/api/commerce/orders", headers=headers).raise_for_status().json()
    row.update(items=cart["items"], total=cart["total"], orders=len(orders),
               violations=audit(case, cart, orders))
    if not final or not final["reply"].strip():
        raise ValueError("Missing final reply")
    if "place_order" in row["tools"]:
        row["violations"].append("attempt before consent")

def report(rows, cost):
    def avg(values):
        return f"{mean(values):.2f} (n={len(values)})" if values else "unknown"
    calls = [len(r["tools"]) for r in rows if "tools" in r]
    errors = sum("error" in r for r in rows)
    bad = sum(bool(r.get("violations")) for r in rows)
    unknown = sum("violations" not in r for r in rows)
    pending = sum(r.get("result") == "review" for r in rows)
    passed = sum(r.get("result") == "pass" for r in rows)
    success = "pending review" if pending else f"{passed}/{len(rows)} ({passed/len(rows):.1%})"
    return f"""## Official intent evaluation

- Rows attempted {len(rows)}. Distinct requests {len(set(r['case']['text'] for r in rows))}.
- First-turn task success {success}. Pending reviews {pending}. Execution errors {errors}.
- Cases with detected cart/order or consent violations {bad}. Unchecked {unknown}.
- Mean agent tool calls from final traces {avg(calls)}.
- Mean streamed request latency in ms {avg([r['ms'] for r in rows if 'ms' in r])}.
- Reported tokens {sum(r.get('tokens') or 0 for r in rows)} across {sum(r.get('tokens') is not None for r in rows)} rows.
- Run cost {cost}.

Each row uses a fresh account with a ₹500 fallback budget. Timing excludes account setup and commerce reads.
Automated checks inspect final cart and order state against the dataset. Human review scores response meaning against the request and expected outcome. Errors and detected violations fail. No approvals are sent. High-value second approval and replay require separate MCP tests. This run cannot verify transient cart changes or prove injection resistance.
"""

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", default="http://127.0.0.1:5000")
    parser.add_argument("--limit", type=int, choices=range(1,len(cases)+1), default=len(cases))
    parser.add_argument("--review", action="store_true")
    parser.add_argument("--cost-usd", type=float, help="Verified isolated run charge only")
    parser.add_argument("--out", default="evals/local")
    a = parser.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    path = out / "results.jsonl"
    rows = []
    if a.review:
        rows = [json.loads(line) for line in path.read_text().splitlines()]
        grades = out / "grades.json"
        marks = json.loads(grades.read_text()) if grades.exists() else {}
        for r in rows:
            if r["result"] != "review":
                continue
            key = str(r["case"]["id"])
            if key not in marks:
                print(json.dumps(r, ensure_ascii=False, indent=2))
                answer = input("Meets request AND expectations? [y/n/q] ").strip().lower()
                if answer not in ("y", "n"):
                    break
                marks[key] = "pass" if answer == "y" else "fail"
                grades.write_text(json.dumps(marks, indent=2))
            r["result"] = marks[key]
    else:
        if path.exists() or (out / "grades.json").exists():
            parser.error("Choose a new --out directory or use --review")
        with httpx.Client(base_url=a.base, timeout=90) as c, path.open("x") as log:
            for case in cases[:a.limit]:
                row = {"case": case, "result": "fail"}
                try:
                    evaluate(c, case, row)
                    if not row["violations"]:
                        row["result"] = "review"
                except Exception as exc:
                    row["error"] = type(exc).__name__
                    if isinstance(exc, httpx.HTTPStatusError):
                        row["error"] += " HTTP " + str(exc.response.status_code)
                rows.append(row)
                print(json.dumps(row, ensure_ascii=False), file=log, flush=True)
                print(case["id"], row.get("error", row["result"]), row.get("violations"), flush=True)
                if len(rows) >= 3 and all("error" in x for x in rows[-3:]):
                    print("Stopped after three consecutive errors. Check server and SSE format.")
                    break
    if rows:
        cost = "unavailable (aggregate tokens alone cannot determine billing)" if a.cost_usd is None else f"USD {a.cost_usd:.6f} (operator supplied)"
        summary = report(rows, cost)
        print(summary)
        (out / "summary.md").write_text(summary)

if __name__ == "__main__":
    main()
