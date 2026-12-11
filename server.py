"""Run the sample MCP server over stdio or Streamable HTTP."""

import argparse
import os

from mcp.server.fastmcp import FastMCP
from mcp.types import ToolAnnotations

from tools import (
    conversions,
    dates,
    json_tools,
    math_tools,
    mock_data,
    random_data,
    strings,
    text_analysis,
)


mcp = FastMCP(
    "Sample Tools",
    host="127.0.0.1",
    port=8000,
    stateless_http=True,
    json_response=True,
)

mcp.add_tool(math_tools.calculate, structured_output=True)
mcp.add_tool(strings.change_case, structured_output=True)
mcp.add_tool(strings.replace_text, structured_output=True)
mcp.add_tool(dates.current_utc_time, structured_output=True)
mcp.add_tool(dates.add_days, structured_output=True)
mcp.add_tool(conversions.convert_length, structured_output=True)
mcp.add_tool(random_data.random_integers, structured_output=True)
mcp.add_tool(random_data.generate_uuids, structured_output=True)
mcp.add_tool(json_tools.format_json, structured_output=True)
mcp.add_tool(text_analysis.analyze_text, structured_output=True)
mcp.add_tool(mock_data.list_mock_user_ids, structured_output=True)
mcp.add_tool(mock_data.get_mock_user, structured_output=True)
mcp.add_tool(
    mock_data.random_habit_about_me,
    annotations=ToolAnnotations(readOnlyHint=True),
    structured_output=True,
)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--transport", choices=("stdio", "streamable-http"), default="stdio")
    parser.add_argument("--host", default=mcp.settings.host, help="HTTP bind address (default: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=mcp.settings.port, help="HTTP port (default: 8000)")
    args = parser.parse_args()

    if not 1 <= args.port <= 65535:
        parser.error("--port must be between 1 and 65535")
    mcp.settings.host = args.host
    mcp.settings.port = args.port

    # Render forwards the service's public hostname in the Host header.
    render_hostname = os.environ.get("RENDER_EXTERNAL_HOSTNAME")
    if args.transport == "streamable-http" and render_hostname and mcp.settings.transport_security:
        mcp.settings.transport_security.allowed_hosts.append(render_hostname)

    mcp.run(transport=args.transport)


if __name__ == "__main__":
    main()
