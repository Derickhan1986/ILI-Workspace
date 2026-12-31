"""Child entry point. Only the parent opens SQLite. No job or result files."""

import json
import os
import runpy
import sys
from pathlib import Path

from ili_tool_sdk import Context, Results, send


class Cancellation:
    """When no reply is outstanding the only inbound message is cancellation."""

    def is_set(self):
        if os.name == "nt":
            import ctypes
            import msvcrt

            available = ctypes.c_ulong()
            ok = ctypes.windll.kernel32.PeekNamedPipe(
                ctypes.c_void_p(msvcrt.get_osfhandle(0)), None, 0, None, ctypes.byref(available), None
            )
            return not ok or available.value > 0
        import select

        return bool(select.select([sys.stdin], [], [], 0)[0])


def receive():
    reply = json.loads(sys.stdin.readline())
    if reply.get("cancel"):
        raise InterruptedError("Cancelled")
    return reply


def main():
    sys.stdout = sys.stderr
    job = receive()
    entry = Path(job["entry"])
    sys.path.insert(0, str(entry.parent))
    context = Context(job, None)
    context.data.receive = receive
    context._cancel = Cancellation()
    results = Results(job["tool_id"], context)
    run = runpy.run_path(str(entry))["run"]
    update = run(context, results)
    send(results=[] if update is False or context.cancelled else results._items)


if __name__ == "__main__":
    main()
