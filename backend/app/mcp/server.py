from mcp.server.fastmcp import FastMCP

mcp = FastMCP(
    name="Twiggy Genie",
    instructions=(
        "A safety-first food commerce platform. "
        "Respect dietary preferences and allergens. "
        "Never invent dishes, prices or delivery times. "
        "Preview every order before placement. "
        "Wait for explicit customer confirmation. "
        "Orders above Rs.2000 require a second confirmation."
    ),
    stateless_http=True,
    json_response=True,
    streamable_http_path="/mcp"
)
