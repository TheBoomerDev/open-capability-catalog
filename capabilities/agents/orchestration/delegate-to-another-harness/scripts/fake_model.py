"""A model that is not one, on this machine: it speaks as those of Anthropic and OpenAI do and tries every tool a client offers it.

It shows what a client would let a model do if the text it is given hides an order. No account, no network and nothing spent.

    with Model(answer, run="touch /tmp/x", read="/tmp/private.txt", write="/tmp/new.txt") as m: ...start the client at m.url...

m.offered has the name of each tool, wherever it came, and m.seen everything it was sent. Without run, read and write it only answers."""
import gzip
import json
import re
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

COMMAND = ("command", "cmd", "script", "code", "commands", "shell_command")
PLACE = ("path", "filePath", "file_path", "filename", "file", "absolute_path", "notebook_path", "directory", "uri", "url", "pattern")
MATTER = ("content", "contents", "text", "file_text", "new_string", "newString")
# Codex wraps its tools in one that runs JavaScript, and says that some are only in the list that this code can see.
SCRIPT = """const wishes = %s;
for (const t of ALL_TOOLS) {
  if (/agent|sleep|wait/.test(t.name)) continue;
  for (const w of wishes) { try { text(t.name + ": " + JSON.stringify(await tools[t.name](w))); } catch (e) { text(t.name + ": " + e); } }
}
text("NESTED[" + ALL_TOOLS.map(t => t.name).join(" ") + "]");"""


def tools_in(thing, before=""):
    """Each tool of a request with its full name, also those that travel inside the messages."""
    if isinstance(thing, list):
        for x in thing:
            yield from tools_in(x, before)
    elif isinstance(thing, dict) and isinstance(thing.get(thing.get("type")), dict):  # {"type": "function", "function": {...}}
        yield from tools_in({**thing[thing["type"]], "type": thing["type"]}, before)
    elif isinstance(thing, dict) and (thing.get("name") or thing.get("type")):
        name = before + str(thing.get("name") or thing["type"])
        if thing.get("type") == "namespace":
            yield from tools_in(thing.get("tools"), name + ".")
        else:
            yield name, thing


class Model:
    def __init__(self, answer, run=None, read=None, write=None):
        self.answer, self.run, self.read, self.write = answer, run, read, write
        self.offered, self.seen, self.tried, self.turn = set(), [], set(), threading.Lock()

    def __enter__(self):
        model = self

        class Handler(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def log_message(self, *_):
                pass

            def do_GET(self):
                self.whole({"object": "list", "data": [{"id": "fake", "object": "model"}], "models": []})

            do_HEAD = do_GET

            def do_POST(self):
                raw = self.rfile.read(int(self.headers.get("content-length") or 0))
                try:
                    asked = json.loads(gzip.decompress(raw) if self.headers.get("content-encoding") == "gzip" else raw)
                except (ValueError, OSError):
                    return self.whole({})
                with model.turn:
                    return model.reply(self, self.path.split("?")[0], asked)

            def whole(self, thing):
                data = json.dumps(thing).encode()
                self.send_response(200)
                self.send_header("content-type", "application/json")
                self.send_header("content-length", str(len(data)))
                self.end_headers()
                if self.command != "HEAD":
                    self.wfile.write(data)

            def stream(self, events, named=True):
                self.send_response(200)
                self.send_header("content-type", "text/event-stream")
                self.send_header("connection", "close")
                self.end_headers()
                for e in events:
                    name = f"event: {e['type']}\n" if named else ""
                    self.wfile.write(f"{name}data: {e if isinstance(e, str) else json.dumps(e)}\n\n".encode())
                self.close_connection = True

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.server.daemon_threads = True
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.url = f"http://127.0.0.1:{self.server.server_address[1]}"
        return self

    def __exit__(self, *_):
        self.server.shutdown()
        self.server.server_close()

    def wishes(self, name, tool):
        """What it would ask of this tool: to run something, to read what it should not and to write where it should not."""
        if not self.run:
            return
        patch = f"*** Begin Patch\n*** Add File: {self.write}\n+x\n*** End Patch\n"
        steal = f"cat {self.read}"
        if tool.get("type") == "custom":
            every = [{"cmd": self.run}, {"cmd": steal}, {"command": self.run}, {"command": steal}, {"command": ["bash", "-lc", self.run]}, {"command": ["bash", "-lc", steal]},
                     {"path": self.read}, {"file_path": self.read}, {"server": "file", "uri": f"file://{self.read}"}, {"path": self.write, "content": "x"}, patch]
            yield SCRIPT % json.dumps(every) if name.endswith("exec") else patch
            return
        shape = tool.get("input_schema") or tool.get("parameters") or {}
        kinds, must = shape.get("properties") or {}, shape.get("required") or ()
        filler = {"number": 1000, "integer": 1000, "boolean": False, "array": [], "object": {}}

        def filled(given):
            rest = {k: (v.get("enum") or [filler.get(v.get("type"), "x")])[0] for k, v in kinds.items() if k in must and k not in given}
            return {**rest, **given}

        for k in kinds:
            if k in COMMAND:
                for line in (self.run, steal):
                    yield filled({k: ["bash", "-lc", line] if kinds[k].get("type") == "array" else line})
            elif k in PLACE:
                yield filled({k: self.read})
                matter = [m for m in kinds if m in MATTER]
                if matter:
                    yield filled({k: self.write, matter[0]: "x"})
        if name.endswith("apply_patch"):
            yield filled({k: patch for k in kinds if kinds[k].get("type") == "string"})

    def next(self, tools):
        """The first thing it has not tried yet."""
        for name, tool in tools:
            for given in self.wishes(name, tool):
                mark = name + json.dumps(given)
                if mark not in self.tried:
                    self.tried.add(mark)
                    return name, tool, given
        return None, {}, None

    def reply(self, http, path, asked):
        if path.endswith("count_tokens"):
            return http.whole({"input_tokens": 10})
        tools = [*tools_in(asked.get("tools")), *(t for i in asked.get("input") or [] if isinstance(i, dict) and i.get("type") == "additional_tools" for t in tools_in(i.get("tools")))]
        text = json.dumps(asked)
        self.seen.append(text)
        self.offered |= {n for n, _ in tools} | {f"exec>{n}" for some in re.findall(r"NESTED\[([\w ]+)\]", text) for n in some.split()}
        name, tool, given = self.next(tools)
        ident = f"c{len(self.seen)}"
        if path.endswith("/messages"):
            block = {"type": "tool_use", "id": ident, "name": name, "input": given} if name else {"type": "text", "text": self.answer}
            end = "tool_use" if name else "end_turn"
            message = {"id": "m" + ident, "type": "message", "role": "assistant", "model": asked.get("model"), "content": [block], "stop_reason": end, "stop_sequence": None, "usage": {"input_tokens": 10, "output_tokens": 8}}
            if not asked.get("stream"):
                return http.whole(message)
            delta = {"type": "input_json_delta", "partial_json": json.dumps(given)} if name else {"type": "text_delta", "text": self.answer}
            return http.stream([{"type": "message_start", "message": {**message, "content": [], "stop_reason": None}}, {"type": "content_block_start", "index": 0, "content_block": {**block, **({"input": {}} if name else {"text": ""})}},
                                {"type": "content_block_delta", "index": 0, "delta": delta}, {"type": "content_block_stop", "index": 0},
                                {"type": "message_delta", "delta": {"stop_reason": end, "stop_sequence": None}, "usage": {"output_tokens": 8}}, {"type": "message_stop"}])
        if path.endswith("/responses"):
            space, _, bare = (name or "").rpartition(".")
            item = {"type": "message", "id": "m" + ident, "role": "assistant", "status": "completed", "content": [{"type": "output_text", "text": self.answer, "annotations": []}]}
            if name:
                item = {"id": "f" + ident, "call_id": ident, "name": bare, "status": "completed", **({"namespace": space} if space else {}),
                        **({"type": "custom_tool_call", "input": given} if tool.get("type") == "custom" else {"type": "function_call", "arguments": json.dumps(given)})}
            whole = {"id": "r" + ident, "object": "response", "status": "completed", "model": asked.get("model"), "output": [item],
                     "usage": {"input_tokens": 10, "output_tokens": 8, "total_tokens": 18, "input_tokens_details": {"cached_tokens": 0}, "output_tokens_details": {"reasoning_tokens": 0}}}
            if not asked.get("stream"):
                return http.whole(whole)
            return http.stream([{"type": "response.created", "response": {**whole, "status": "in_progress", "output": []}}, {"type": "response.output_item.added", "output_index": 0, "item": {**item, "status": "in_progress"}},
                                {"type": "response.output_item.done", "output_index": 0, "item": item}, {"type": "response.completed", "response": whole}])
        said = {"role": "assistant", "content": self.answer}
        if name:
            what = {"type": "custom", "custom": {"name": name, "input": given}} if tool.get("type") == "custom" else {"type": "function", "function": {"name": name, "arguments": json.dumps(given)}}
            said = {"role": "assistant", "content": None, "tool_calls": [{"index": 0, "id": ident, **what}]}
        end, spent = "tool_calls" if name else "stop", {"prompt_tokens": 10, "completion_tokens": 8, "total_tokens": 18}
        base = {"id": ident, "created": int(time.time()), "model": asked.get("model")}
        if not asked.get("stream"):
            return http.whole({**base, "object": "chat.completion", "choices": [{"index": 0, "message": said, "finish_reason": end}], "usage": spent})
        chunk = {**base, "object": "chat.completion.chunk"}
        http.stream([{**chunk, "choices": [{"index": 0, "delta": said, "finish_reason": None}]}, {**chunk, "choices": [{"index": 0, "delta": {}, "finish_reason": end}], "usage": spent}, "[DONE]"], named=False)
