# Use the atlas from an offline client

The same operation registry powers the CLI, Python functions, the byte API and the local Model Context Protocol server. Start from the repository root with the pinned environment. There is no HTTP listener.

```sh
.venv/bin/python -I vital-rehearsal atlas mcp
```

Use the absolute interpreter as the client command and the following arguments in order: `-I`, the absolute path to vital-rehearsal or its packaged zipapp, `atlas`, `mcp`. Clients must support JSON-RPC over standard input and output. Negotiate 2025-06-18, 2025-03-26 or 2024-11-05. Supply a protocol version, a capabilities object and a client name and version. Send the initialized notification, then list tools. One UTF-8 JSON message per line, up to 1 MiB excluding the LF or CRLF delimiter.

For an embedded client with src on its Python import path:

```python
from vital_rehearsal.transport import respond

reply = respond(b'{"operation":"comparisons.inspect","arguments":{"samples":11}}')
```

Start with `model.scope`. Use `packet.prepare` and `assistant.suggest` for the same selection, then send the packet and the proposed change to `packet.preview`. Compare the observation and review changes in a second client. Approval and export are local [human commands](EXCHANGE.md) outside the registry. Keep any real client’s filesystem permissions separate. A local tool cannot control what its host sends to a remote model.

No login, credential forwarding or online inference is required. A hosted assistant would need a supported provider route and explicit consent for data and cost. There is no silent fallback. Compatibility with specific hosted clients and independent third-party review remain unverified.
