# Mock Clinic EHR MCP Server

A fictional clinic with four doctors across three specialties and three patient charts with mock allergies, encounter notes, and visits. The demo seeds visits relative to the clinic's date at startup, including one today and two on future dates. All changes are shared within the running server process and reset when it restarts. Use fictional patient data and visit reasons.

## Install and run

Use Python 3.11 or newer. From the repository root on Windows, run the following commands.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

On macOS or Linux, use `python3` to create the environment and `.venv/bin/python` to run the examples.

For **stdio**, configure your MCP client to launch `server.py` with the virtual environment's Python interpreter. The client starts the process and communicates over standard input and output.

```powershell
.\.venv\Scripts\python.exe server.py --transport stdio
```

For **Streamable HTTP**, run the server and connect your client to `http://127.0.0.1:8000/mcp`. Use `--port` to choose a different port.

```powershell
.\.venv\Scripts\python.exe server.py --transport streamable-http
```

## Appointment workflow

1. Use `list_patients` to choose a fictional patient such as Avery Chen (`p001`). Use `list_doctors` to find a doctor or filter by specialty.
2. Call `find_available_slots` with the doctor and patient IDs. By default it searches the rest of today and the following six days. Slots are 30 minutes and use India Standard Time (`Asia/Kolkata`, UTC+05:30). To search a single date, supply only `start_date`.
3. Use `book_appointment` with the patient ID, doctor ID, local date (`YYYY-MM-DD`), local start time (`HH:MM`), and a fictional visit reason. The server checks the doctor's and patient's schedules before booking.
4. Use the returned `appointment_id` to look up, reschedule, or cancel the visit. Rescheduling retains the same ID and can switch doctors. Cancellation frees the slot and keeps the visit in the chart.

Try asking your MCP client: “Find the next Family Medicine opening for mock patient p001 and book a routine follow-up. Show the appointment ID and the local date and time.”

With MCP Inspector, start the HTTP server once and run the following commands in a second terminal. Each call reaches the same running clinic.

```powershell
npx -y @modelcontextprotocol/inspector --cli http://127.0.0.1:8000/mcp --transport http --method tools/list
npx -y @modelcontextprotocol/inspector --cli http://127.0.0.1:8000/mcp --transport http --method tools/call --tool-name find_available_slots --tool-arg doctor_id=d001 --tool-arg patient_id=p001
```

## Tool catalog

| Tool | What it does |
| --- | --- |
| `list_doctors` | Lists doctors, optionally filtered by specialty |
| `get_doctor` | Gets a doctor's profile by ID |
| `list_patients` | Lists fictional patient profiles and IDs |
| `get_patient_chart` | Shows a patient profile, recorded allergies, encounter notes, and visits |
| `find_available_slots` | Finds future slots, optionally filtered by dates, doctor, specialty, and patient |
| `book_appointment` | Books a free slot for a fictional patient |
| `list_appointments` | Lists visits, optionally filtered by patient, doctor, status, or date range |
| `get_appointment` | Looks up an appointment by ID |
| `reschedule_appointment` | Moves a future scheduled appointment to another slot |
| `cancel_appointment` | Cancels a future scheduled appointment |

The MCP tools return structured responses. Availability and appointment timestamps include the clinic's UTC offset, so a timestamp ending in `T14:30:00+05:30` maps to `start_time` of `14:30`.

## Connect an MCP client

For local clients that accept an `mcpServers` configuration, use absolute paths to the Python interpreter and server script.

```json
{
  "mcpServers": {
    "mock-clinic-ehr": {
      "command": "C:/path/to/project/.venv/Scripts/python.exe",
      "args": ["C:/path/to/project/server.py", "--transport", "stdio"]
    }
  }
}
```

For a Streamable HTTP client, enter the running server's URL with `/mcp` at the end.

## Deploy the demo on Render

Create a Python Web Service from the repository and use the directory containing `server.py` as the service root.

| Field | Value |
| --- | --- |
| Build Command | `pip install -r requirements.txt` |
| Start Command | `python server.py --transport streamable-http --host 0.0.0.0 --port "$PORT"` |

Use `https://your-service.onrender.com/mcp` as the MCP endpoint. The demo service is public and has no authentication. Anyone who can reach the endpoint can view and change its fictional appointments.
