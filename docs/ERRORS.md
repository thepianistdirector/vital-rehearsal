# Fix a rejected research command

The code table applies after the research CLI has parsed a command. Missing flags and invalid choices instead print usage to standard error, leave standard output empty and exit 2. For example, `research seal draft.json` needs `--output FILE`. JSON input is limited to 1 MiB including whitespace. Very large integers are checked against field bounds before float conversion.

Exit 2 with JSON state `REJECTED_OR_FAILED` includes a stable `code` and a readable `reason`. Match the code in scripts. Fix drafts before sealing to fresh paths. Preserve failed attempts and altered files separately. A completed inspection can still describe a failed execution.

| Code | Meaning | Next step |
|---|---|---|
| VR-E001 | Study root has the wrong type | Start from the JSON object produced by research example. |
| VR-E002 | Missing or changed seal | Recover the original study or seal a new draft. |
| VR-E003 | Study predates versioned cards | Use the trusted retained source.pyz for replay. |
| VR-E004 | Unknown schema | Generate a new draft using the matching runner. |
| VR-E005 | Wrong or missing time_unit | Convert all time values to seconds and declare second. |
| VR-E006 | Unknown model | Choose a built-in from research models. |
| VR-E007 | Missing or extra fields | Compare keys against a fresh example for that model. |
| VR-E008 | Card revision differs | Retrieve the matching runner or start a new study. |
| VR-E009 | Source digest differs | Restore the trusted source version. |
| VR-E010 | Unsupported solver | Choose a method from the card. |
| VR-E011 | Invalid timeout_s | Choose 0.01 to 120 seconds. |
| VR-E012 | Invalid samples | Use an integer from 2 to 2001. |
| VR-E013 | Invalid servers | Use an integer from 1 to 16. |
| VR-E014 | Invalid jobs list | Supply 1 to 10000 fictional jobs. |
| VR-E015 | Invalid service_delay_s | Use a delay from 0 to 100 seconds. |
| VR-E016 | Invalid job fields | Supply only id, arrival_s and service_s. |
| VR-E017 | Duplicate or malformed job ID | Use a unique ASCII ID up to 64 characters with letters or digits and optional hyphens or underscores. |
| VR-E018 | Nonregular entry in bundle | Inspect a clean copy with regular files only. |
| VR-E019 | Files differ from the manifest | Preserve the discrepancy and obtain the original bundle. |
| VR-E020 | Study seal differs inside the bundle | Recover the intact original from a trusted source. |
| VR-E021 | Duplicate JSON key | Write each key once. |
| VR-E022 | Nonfinite JSON token | Supply a finite number. |
| VR-E023 | Literal loses precision or is nonfinite | Use an exactly round-tripping supported value. |
| VR-E024 | Unsupported numeric literal | Check the number’s representation. |
| VR-E025 | Nesting beyond 32 levels | Rebuild from a flat example. |
| VR-E026 | Nonfinite decoded number | Check all numeric fields for finite values. |
| VR-E027 | JSON above 1 MiB | Reduce the development fixture size. |
| VR-E028 | Invalid UTF-8 JSON | Correct encoding and JSON syntax. |
| VR-E029 | File cannot be opened | Check the path and read permissions on the original file. |
| VR-E030 | Input is not a regular file | Select the actual file in the bundle. |
| VR-E031 | File exceeds the byte limit | Use a smaller supported input or restore the original. |
| VR-E032 | Invalid arrival_s | Use 0 to 1000000 seconds. |
| VR-E033 | Invalid service_s | Use 0.001 to 10000 seconds. |
| VR-E034 | Invalid rtol | Use a justified relative tolerance from 1e-11 to 1e-3. |
| VR-E035 | Invalid atol | Use a justified absolute tolerance from 1e-13 to 1e-3. |
| VR-E036 | Invalid max_step_s | Use 0.001 to 1 second. |
| VR-E037 | Invalid duration_s | Use 0.01 to 10 seconds. |
| VR-E038 | Invalid resistance_scale | Keep the mathematical exercise within 0.9 to 1.1. |
| VR-E039 | Other command or file error | Read the reason, check paths and permissions, and use a fresh destination. |
