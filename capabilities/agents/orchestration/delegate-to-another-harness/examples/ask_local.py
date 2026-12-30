#!/usr/bin/env python3
"""A program of yours, for the routes with `"cli": "other"`: the assignment comes in by its input and the answer goes out by its output.

This one asks a model of this machine through Ollama, so nothing leaves it. Change MODEL, or the address, for whatever you use."""
import json
import sys
import urllib.request

MODEL, ADDRESS = "qwen3:30b", "http://127.0.0.1:11434/api/generate"

# On most machines Ollama keeps 4,096 tokens and drops the rest of a long text without saying so: here it has room, and if it is not enough, it stops.
asked = {"model": MODEL, "prompt": sys.stdin.read(), "format": "json", "stream": False, "truncate": False, "options": {"num_ctx": 32768}}
request = urllib.request.Request(ADDRESS, json.dumps(asked).encode(), {"content-type": "application/json"})
with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(request) as said:
    print(json.load(said)["response"])
