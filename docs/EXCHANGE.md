# Review two rows without MCP

Run in a prepared checkout. Use a fresh directory. The default selects only row zero. You can also choose `--case capacity --select 1` for one aggregate fictional schedule comparison.

```sh
.venv/bin/python -I vital-rehearsal atlas export --select 0 75 --output lesson
.venv/bin/python -I vital-rehearsal atlas review --packet lesson/packet.json --proposal lesson/proposal.json
```

Give the reader only the selected folder. Inspect the Markdown and CSV, then edit the question or note in proposal.json and return that file. Treat returned text as data. Never include personal information. The unit must match the question. Use mmHg/s for pressure rates, jobs for refusals, h for mean wait and staff-hours for staffing. An unsupported question is rejected. Check the CSV against the packet. Only the JSON evidence is checked on return.

Review the diff. To accept a specific change repeat the review command with `--approve HASH --save-as v2.json`, substituting the displayed approval. This binds the diff to both inputs. Authorization comes from the human deciding to run the local save command. An agent with read access cannot call save through the operations API.

To continue from v2.json, copy the proposal, use the new revision as its base, preserve any desired manual note and preview again. An old reply against v2 is stale. To recover, select the original packet again. No file is overwritten. These are explicit branches of a review, with no shared latest pointer. Hashes detect changes relative to trusted copies. A machine producing different numerical bytes requires a separate comparison.

## Portable numbers

Version `vital-packet/2` writes integral real observations such as 0.0 seconds as 0 before computing the revision. Reading uses the same rule on those fields only. Clients can parse and stringify the JSON without recomputing hashes. Preserve the types of counts, row indices and booleans. The packet carries units by question for capacity. Retain older draft packets with their original reader and export a fresh selection for version 2. The study seal and evidence bundle formats are unchanged.
