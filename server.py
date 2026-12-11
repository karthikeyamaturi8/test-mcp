"""Run the mock EHR MCP server over stdio or Streamable HTTP."""

import argparse
import os

from mcp.server.fastmcp import FastMCP
from mcp.types import ToolAnnotations

from tools import appointments, directory


mcp = FastMCP(
    "Mock Clinic EHR",
    instructions=(
        "This clinic uses fictional patients and doctors. Use list_patients and list_doctors "
        "to find demo IDs, then find_available_slots before booking or rescheduling. "
        "Appointment dates and times are in Asia/Kolkata."
    ),
    host="127.0.0.1",
    port=8000,
    stateless_http=True,
    json_response=True,
)

for read_tool in (
    directory.list_doctors,
    directory.get_doctor,
    directory.list_patients,
    appointments.get_patient_chart,
    appointments.find_available_slots,
    appointments.list_appointments,
    appointments.get_appointment,
):
    mcp.add_tool(
        read_tool,
        annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=False),
        structured_output=True,
    )

mcp.add_tool(
    appointments.book_appointment,
    annotations=ToolAnnotations(destructiveHint=False, openWorldHint=False),
    structured_output=True,
)
for update_tool in (appointments.reschedule_appointment, appointments.cancel_appointment):
    mcp.add_tool(
        update_tool,
        annotations=ToolAnnotations(destructiveHint=True, idempotentHint=True, openWorldHint=False),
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
