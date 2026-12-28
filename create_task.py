import json
import urllib.request

URL = "http://localhost:8069/jsonrpc"
DB = "relearn-odoo"
USERNAME = "admin"
PASSWORD = "admin"


def jsonrpc(service, method, args):
    payload = {
        "jsonrpc": "2.0",
        "method": "call",
        "params": {"service": service, "method": method, "args": args},
        "id": 1,
    }
    request = urllib.request.Request(
        URL,
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(request) as response:
        body = json.loads(response.read().decode())
    if body.get("error"):
        raise RuntimeError(body["error"])
    return body["result"]


uid = jsonrpc("common", "authenticate", [DB, USERNAME, PASSWORD, {}])
print("uid", uid)

task_id = jsonrpc(
    "object",
    "execute_kw",
    [DB, uid, PASSWORD, "todo.task", "create", [{"name": "Created from JSON-RPC"}]],
)
print("created", task_id)

rows = jsonrpc(
    "object",
    "execute_kw",
    [
        DB, uid, PASSWORD, "todo.task", "search_read",
        [[["id", "=", task_id]]],
        {"fields": ["name", "reference", "state"]},
    ],
)
print(rows)