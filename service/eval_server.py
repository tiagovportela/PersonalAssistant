"""The layer as an MCP server over stdio, on a frozen copy of the store, for evaluation runs only.

`pwi eval numbers --claude N` points Claude Code at this instead of the service, so Claude answers from the
same copy every time and nothing it does changes the live store: it doesn't collect, doesn't log searches, and
refuses every write tool.

Run: python3 -I service/eval_server.py PATH_TO_SNAPSHOT
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "contracts")]

import json  # noqa: E402
import os  # noqa: E402

from handlers import Layer, RpcError, text_result  # noqa: E402
from tools import TOOLS  # noqa: E402

READ_ONLY = {t["name"] for t in TOOLS if t["annotations"]["readOnlyHint"]} - {"read_confidential"}


class FrozenLayer(Layer):
    def call_tool(self, name, args):
        trace = os.environ.get("PWI_EVAL_TRACE")
        if trace:  # which tools Claude called, with what, so a wrong answer can be traced
            with open(trace, "a") as f:
                f.write(json.dumps({"tool": name, "args": args}, ensure_ascii=False) + "\n")
        if name not in READ_ONLY:
            return text_result(f"{name} isn't available in an evaluation run: it only reads a frozen copy.", is_error=True)
        return super().call_tool(name, args)

    def handle(self, method, params):
        if method == "tools/list":
            return {"tools": [t for t in TOOLS if t["name"] in READ_ONLY]}
        return super().handle(method, params)


def main():
    if len(sys.argv) != 2 or not Path(sys.argv[1]).is_file():
        print("usage: eval_server.py PATH_TO_SNAPSHOT", file=sys.stderr)
        return 2
    layer = FrozenLayer(Path(sys.argv[1]))
    layer.collect, layer.log_searches = False, False
    for line in sys.stdin:
        if not line.strip():
            continue
        try:
            msg = json.loads(line)
        except ValueError:
            reply = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Parse error"}}
        else:
            if not isinstance(msg, dict) or msg.get("method") is None or "id" not in msg:
                continue
            try:
                reply = {"jsonrpc": "2.0", "id": msg["id"], "result": layer.handle(msg["method"], msg.get("params") or {})}
            except RpcError as e:
                reply = {"jsonrpc": "2.0", "id": msg["id"], "error": {"code": e.code, "message": e.message}}
            except Exception as e:  # noqa: BLE001
                reply = {"jsonrpc": "2.0", "id": msg["id"], "error": {"code": -32603, "message": f"{type(e).__name__}"}}
        sys.stdout.write(json.dumps(reply, ensure_ascii=False) + "\n")
        sys.stdout.flush()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
