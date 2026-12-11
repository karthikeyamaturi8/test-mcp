# Sample Tools MCP Server

A standalone Python server built with FastMCP from the [official MCP Python SDK 1.x](https://github.com/modelcontextprotocol/python-sdk/tree/v1.x). It exposes 13 tools through standard MCP transports. Mock records live in memory, and the server needs no credentials, database, or model connection.

## Install

Use Python 3.11 or newer. From this folder, create a virtual environment and install the SDK.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

On macOS or Linux, use `python3` to create the environment and `.venv/bin/python` wherever the examples use `.\.venv\Scripts\python.exe`.

## Run

For **stdio**, configure your MCP client to launch the following command. The client starts the process and communicates through its standard input and output. A manual launch waits for incoming MCP messages.

```powershell
.\.venv\Scripts\python.exe server.py --transport stdio
```

For **Streamable HTTP**, start the server in a terminal and connect your client to `http://127.0.0.1:8000/mcp`. Choose a different port with `--port` if needed. The HTTP server binds to loopback.

```powershell
.\.venv\Scripts\python.exe server.py --transport streamable-http
```

## Deploy on Render

Create a Python Web Service from the repository. Use the directory containing `server.py` and `requirements.txt` as the service root and leave the HTTP health check path blank to use Render's default TCP check.

| Field | Value |
| --- | --- |
| Build Command | `pip install -r requirements.txt` |
| Start Command | `python server.py --transport streamable-http --host 0.0.0.0 --port "$PORT"` |

Render supplies `PORT` and the service hostname. Once deployed, add `/mcp` to the service URL, for example `https://your-service.onrender.com/mcp`. In ChatGPT, open **Plugins → Add custom MCP server**, select **Server URL**, paste that endpoint, and select **No authentication** for this sample. The Render endpoint is publicly reachable. [Render Web Services](https://render.com/docs/web-services) · [ChatGPT custom MCP setup](https://developers.openai.com/api/docs/guides/custom-mcp-server)

## Discover and call tools

Use the [MCP Inspector](https://modelcontextprotocol.io/docs/tools/inspector) to try the server from a machine with Node.js and `npx`. Run these commands from this folder. The Inspector starts the stdio server for each command.

```powershell
npx -y @modelcontextprotocol/inspector --cli .\.venv\Scripts\python.exe server.py --method tools/list
npx -y @modelcontextprotocol/inspector --cli .\.venv\Scripts\python.exe server.py --method tools/call --tool-name change_case --tool-arg text=Hello --tool-arg style=upper
```

For HTTP, start the server first, then run the equivalent commands in a second terminal.

```powershell
npx -y @modelcontextprotocol/inspector --cli http://127.0.0.1:8000/mcp --transport http --method tools/list
npx -y @modelcontextprotocol/inspector --cli http://127.0.0.1:8000/mcp --transport http --method tools/call --tool-name change_case --tool-arg text=Hello --tool-arg style=upper
```

MCP clients use `tools/list` to discover descriptions, input schemas, and output schemas. The `change_case` call above returns `{"text":"HELLO"}` in the `structuredContent` field of the `tools/call` result.

## Connect Claude Desktop or another MCP client

In Claude Desktop, open **Settings → Developer → Edit Config** and merge this entry into `mcpServers`. Replace both paths with absolute paths on your machine, then fully quit and restart Claude Desktop. On macOS, the interpreter path ends in `/.venv/bin/python`.

```json
{
  "mcpServers": {
    "sample-tools": {
      "command": "C:/path/to/project/.venv/Scripts/python.exe",
      "args": ["C:/path/to/project/server.py", "--transport", "stdio"]
    }
  }
}
```

In a new Claude conversation, enable **Sample Tools** if prompted and try asking it to convert `Hello` to uppercase with `change_case`. See the [official MCP guide for Claude Desktop setup](https://modelcontextprotocol.io/docs/develop/build-server#testing-your-server-with-claude-for-desktop).

In another local MCP client, select **stdio** and supply the same command and arguments, or select **Streamable HTTP** and enter `http://127.0.0.1:8000/mcp` while the server is running. Claude's cloud-based custom connectors connect from Anthropic's infrastructure and require a remotely reachable server URL. [Claude custom connector documentation](https://support.claude.com/en/articles/11175166-get-started-with-custom-connectors-using-remote-mcp)

## Tool catalog

| Category | Tools |
| --- | --- |
| Math | `calculate` adds, subtracts, multiplies, or divides two numbers |
| Strings | `change_case` changes Unicode case, and `replace_text` replaces literal substrings |
| Dates and time | `current_utc_time` returns an ISO 8601 timestamp, and `add_days` shifts a calendar date |
| Unit conversions | `convert_length` converts among metric and imperial length units |
| Random data | `random_integers` draws integers with an optional seed, and `generate_uuids` creates UUIDv4 strings |
| JSON | `format_json` validates and reserializes JSON in pretty or compact form |
| Text analysis | `analyze_text` counts characters, lines, words, and case-insensitive word frequencies |
| Mock data | `list_mock_user_ids` lists fictional user IDs, `get_mock_user` retrieves a user by ID, and `random_habit_about_me` picks one of 12 sample profile habits |

Tool implementations live in `tools/`. The entry point in `server.py` registers them with one FastMCP instance.

Ask your MCP client to “Use `random_habit_about_me` to tell me one random sample habit.” The tool takes no arguments and returns a `habit` string with `is_sample: true`. Each call draws independently, so repeats are possible. The sample text lives in `SAMPLE_HABITS` in `tools/mock_data.py`.
