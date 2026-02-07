import sys
import os
import asyncio
import traceback
import json

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from mcp.server import Server
from mcp.server.stdio import stdio_server
import mcp.types as types

# Try to import logic
try:
    import logic
except ImportError:
    # Fallback if logic.py is missing or broken
    class MockLogic:
        def search_drug(self, *args, **kwargs):
            return [{"error": "Logic module failed to load"}]
        def get_drug_details(self, *args, **kwargs):
            return {"error": "Logic module failed to load"}
        def update_db(self):
            return False
    logic = MockLogic()

server = Server("mcp-tw-drug-lookup")

@server.list_tools()
async def handle_list_tools() -> list[types.Tool]:
    return [
        types.Tool(
            name="search_drug",
            description="Search for Taiwan FDA approved drugs by name (Chinese/English), license ID, applicant, or indication.",
            inputSchema={
                "type": "object",
                "properties": {
                    "keyword": {
                        "type": "string",
                        "description": "Search keyword (e.g., 'Panadol', '普拿疼', '衛部藥製字第012345號', 'fever')."
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Max results to return (default 10).",
                        "default": 10
                    }
                },
                "required": ["keyword"]
            }
        ),
        types.Tool(
            name="get_drug_details",
            description="Get detailed information for a specific drug using its License ID.",
            inputSchema={
                "type": "object",
                "properties": {
                    "license_id": {
                        "type": "string",
                        "description": "Full License ID (e.g., '衛部藥製字第058498號')."
                    }
                },
                "required": ["license_id"]
            }
        ),
        types.Tool(
            name="update_database",
            description="Force update the local drug database from FDA Open Data (may take a few minutes).",
            inputSchema={
                "type": "object",
                "properties": {}
            }
        )
    ]

@server.call_tool()
async def handle_call_tool(name: str, arguments: dict | None) -> list[types.TextContent]:
    if not logic:
        return [types.TextContent(type="text", text="Error: Logic module missing")]

    try:
        if name == "search_drug":
            keyword = arguments.get("keyword")
            limit = arguments.get("limit", 10)
            results = logic.search_drug(keyword, limit)
            
            # Format output
            if not results:
                return [types.TextContent(type="text", text="No drugs found matching keyword.")]
            
            text_out = []
            for r in results:
                text_out.append(f"🆔 {r.get('license_id')}")
                text_out.append(f"💊 {r.get('chinese_name')} ({r.get('english_name')})")
                text_out.append(f"🏭 {r.get('applicant')}")
                text_out.append(f"📝 {r.get('indication')[:100]}...") # Truncate indication
                text_out.append("-" * 30)
            
            return [types.TextContent(type="text", text="\n".join(text_out))]

        elif name == "get_drug_details":
            lic_id = arguments.get("license_id")
            details = logic.get_drug_details(lic_id)
            
            if not details:
                return [types.TextContent(type="text", text="Drug not found.")]
            
            text_out = []
            text_out.append(f"🆔 License ID: {details.get('license_id')}")
            text_out.append(f"💊 Chinese Name: {details.get('chinese_name')}")
            text_out.append(f"🔤 English Name: {details.get('english_name')}")
            text_out.append(f"🏭 Applicant: {details.get('applicant')}")
            text_out.append(f"🧪 Ingredients: {details.get('ingredients')}")
            text_out.append(f"📦 Package: {details.get('package')}")
            text_out.append(f"💊 Form: {details.get('form')}")
            text_out.append(f"📝 Indication: {details.get('indication')}")
            text_out.append(f"💉 Usage: {details.get('usage')}")
            
            return [types.TextContent(type="text", text="\n".join(text_out))]

        elif name == "update_database":
            success = logic.update_db()
            if success:
                return [types.TextContent(type="text", text="Database updated successfully.")]
            else:
                return [types.TextContent(type="text", text="Database update failed.")]

        else:
            raise ValueError(f"Unknown tool: {name}")

    except Exception as e:
        sys.stderr.write(f"Error executing {name}: {str(e)}\n")
        traceback.print_exc(file=sys.stderr)
        return [types.TextContent(type="text", text=f"Error: {str(e)}")]

async def main():
    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream, write_stream,
            server.create_initialization_options()
        )

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except Exception as e:
        sys.stderr.write(f"Fatal server error: {e}\n")
        traceback.print_exc(file=sys.stderr)
