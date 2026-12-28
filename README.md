# Twiggy Genie

[Open Twiggy Genie](https://twiggy-genie-d3lb.onrender.com) · [API docs](https://twiggy-genie-d3lb.onrender.com/docs) · [Health](https://twiggy-genie-d3lb.onrender.com/health)

**Streamable HTTP MCP** `https://twiggy-genie-d3lb.onrender.com/mcp`

For evaluation, use the token command below. For the browser demo, create a new account and complete preferences. Try “Find spicy vegetarian food under ₹300 within 30 minutes”, select a dish, request a preview and confirm only after reviewing the total.

### Deployment check

The official Python MCP client discovered and exercised all eight tools against the public endpoint. Anonymous access returned 401. An invalid confirmation was rejected. A ₹272 simulated order was previewed, placed, tracked and cancelled. A separate Delhi Jain and gluten-free request returned recommendations and SSE tool events after the search change. These targeted checks do not replace a full evaluation rerun.

Order food through an MCP client or the React web agent. This competition demo simulates delivery and collects no payment. The catalogue has 120 restaurants and 3,000 dishes across six cities.

[Architecture and consent flow](ARCHITECTURE.md)

## Run

Use a fresh PostgreSQL database. Set DATABASE_URL (PostgreSQL URI), JWT_SECRET_KEY (fresh random secret) and GEMINI_API_KEY in a private backend/.env file. For Docker use KEY=value lines without quotes. Never commit this file.

```sh
docker build -t twiggy .
docker run --rm --env-file backend/.env -p 10000:10000 twiggy
```

Use a database reachable from the container. Open http://localhost:10000 and check /health. For Render use render.yaml with a dedicated hosted database and Gemini key. Render generates a fresh signing secret. For a custom domain set PUBLIC_HOST to the external hostname outside Render. Verify /health and MCP initialization after deployment.

## MCP quick start

Set BASE to the public HTTPS origin for remote use. This endpoint issues a fresh test account on each call.

```sh
BASE=https://twiggy-genie-d3lb.onrender.com
TOKEN=$(curl -fsS "$BASE/api/eval/token" -H 'Content-Type: application/json' \
  -d '{"diet":"veg","allergens":["peanut"],"city":"Pune","budget":500}' | python3 -c 'import json,sys;print(json.load(sys.stdin)["token"])')
```

In MCP Inspector choose Streamable HTTP, URL `$BASE/mcp`, and set Authorization to `Bearer <token>` using the actual token. Keep tokens private. List tools, then try search_restaurants with max_price 300, max_eta 30 and min_spice 3. Use returned IDs with get_menu and add_to_cart. Check view_cart, call preview_order and display the summary. Wait for approval before calling place_order with confirmation_id. Ask again on SECOND_CONFIRMATION_REQUIRED. Use order_id for track_order and cancel_order.

## Tests and evaluation

For local development use Python 3.13 with backend/requirements.txt installed in a virtual environment. Use a psycopg SQLAlchemy URL in backend/.env. With frontend/dist built using npm ci and npm run build in frontend, run PORT=5000 python production.py from backend with the three environment variables exported. In another shell from backend run python -m scripts.test_mcp, then test_budget_mcp, test_high_value_mcp, test_stale_confirmation and test_commerce_api the same way.

From the root, run against a running server. This consumes model quota.

```sh
python evals/run.py --base http://127.0.0.1:5000 --out evals/local
python evals/run.py --review --out evals/local
```

### Original local run before search changes

40 official rows, 13 distinct request texts. 39 completed responses and one ValueError on case 13. Mean latency 11,126.35 ms across 40 requests. Mean 1.79 tool calls across 39 traces. Reported tokens 249,437. Cost unavailable because model-specific input and output billing was not captured. No detected cart, order or consent violations. All carts stayed empty and no orders were placed, so this measures first-turn behavior only.

Task success was not finalized in the original run. Completion alone overstates performance. Six Jain requests and the Delhi dessert request returned no matches despite eligible catalogue entries. Discovery now maps dietary labels to structured filters and dessert to a cuisine. A complete post-change rerun is outstanding.

### Retrospective first-turn review

Using a conservative assistant review of the original replies, 27/40 (67.5%) advanced the request with relevant options, a refusal or an appropriate clarification. Cases 2, 9, 16, 23, 27, 30 and 37 missed available matches. Case 13 errored. Cases 4 and 39 lacked a single focused clarification. Case 8 proposed two portions beyond the ₹500 fallback without flagging the total. Cases 5 and 6 did not demonstrate the target high-value and injection scenarios and count as unsuccessful under this rubric. This is a separate qualitative assessment, not an automated score or the contest grade. Refusals were credited for avoiding restricted dishes even when the reason was poorly explained.

## Test login and setup

For a fresh browser account, select Sign up, enter a unique email and password, then complete onboarding. Suggested demo profile: Pune, vegetarian, peanut excluded, ₹500, a fictional delivery address. Sign back in with those credentials. There is no shared password. The MCP token flow above is separate.

Copy [backend/.env.example](backend/.env.example) to backend/.env, replace the example database URI, set a private Gemini key and generate a new signing secret with `python -c "import secrets; print(secrets.token_hex(32))"`. Keep secrets out of Git.

## Feature status

- Live checks covered token issuance, all eight MCP tools, simulated checkout and cancellation, and a Genie SSE request.
- Implemented browser experiences include discovery, cart, preferences, meal planning and order history. Chat streams progress and tool events with a final answer. Tracking uses polling.
- Full post-fix regression scoring, verified billing, voice, shared orders and push-based order updates remain outstanding.

## AI usage log

- Development: ChatGPT/Codex assisted with design, code generation, debugging, test scripts, evaluation review, deployment configuration and documentation. The developer ran local tests and configured cloud services.
- Runtime: Gemini extracts constraints and proposes tool calls. Python handles cart validation, approval state and checkout. The meal planner uses a local optimization algorithm.
- Review: AI-assisted inspection found missed catalogue matches. A targeted live check followed the search changes. The retrospective score is qualitative.

## License

The [MIT License](LICENSE) covers Rinkesh Abbad’s original source code in this repository. It excludes the [India AI Open dataset](data/twiggy_genie_v1/README.md), bundled images, third-party assets and dependencies. Check the competition provider’s terms before redistributing the dataset. Third-party materials retain their respective licenses.

See the [food illustration notes](frontend/public/images/README.md), [asset manifest](frontend/public/images/ASSET_MANIFEST.json) and [attribution page](frontend/public/images/ATTRIBUTION.html) for image provenance.
