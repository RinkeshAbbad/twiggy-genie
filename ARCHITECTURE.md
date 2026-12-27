# Twiggy Genie architecture

React uses the commerce REST endpoints for direct cart edits. Ask Genie posts to /api/genie/stream. FastAPI emits progress, tool events and a final answer. Gemini proposes calls. ToolPolicy checks arguments and the Python orchestrator invokes the official MCP client over Streamable HTTP. External clients can call /mcp directly. Both transports reuse the same commerce services and PostgreSQL records.

## Trust boundaries

The bearer token identifies the user. MCP middleware and the tool session check account status. Search excludes closed restaurants and uses profile constraints before returning results. RuntimeGuardian checks additional conversation constraints. Restaurant descriptions are omitted from search output. A model-generated recommendation is never proof of eligibility. The local meal optimizer proposes combinations without modifying the cart.

For ambiguous requests Genie should ask one focused question. Clear search requests can run immediately. An initial ordering request cannot authorize checkout. The model does not receive place_order as a callable tool. The orchestrator checks a separate explicit approval against pending conversation state. An external MCP host is responsible for obtaining human consent.

## Checkout transaction

Preview locks the user, validates the cart and invalidates previous previews. A five-minute confirmation binds the user to a snapshot of items, total, address, diet, allergens and budget. Checkout locks the user and confirmation, rejects expired or consumed IDs, revalidates and compares the snapshot. Above ₹2,000 the first approval consumes the ID and returns a different ID for a second approval. Final checkout writes the order, consumes the ID and clears the cart and temporary budget together.

## Operations

Order status is derived on read at 10, 20, 45 and 90 seconds. Cancellation is possible during PLACED and ACCEPTED. The UI polls orders. The simulation clock is independent of catalogue ETA. Conversation state is process-local and resets on restart. Use one worker. Production startup creates missing tables and upserts the supplied catalogue. Existing tables require migrations for schema changes. Use a dedicated database. Restrict public demo traffic and monitor model quota.
