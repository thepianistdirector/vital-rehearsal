# Can another reader reproduce these rows?

Give a reader a [selected packet](EXCHANGE.md) and its revision through a trusted channel. From their own prepared checkout, they can run

```sh
.venv/bin/python -I vital-rehearsal atlas replicate --packet lesson/packet.json --output receipt.json
```

Only built-in computations run. The reader checks the review structure and parent digest format. A numerical match cannot establish authorship, the truth of a note or the existence of a parent file. Packet content is never executed. Inspection checks the packet digest first. A different unit, source or assumption stops numeric comparison. Review the retained receipt and the original together.

| State | Exit | Meaning |
|---|---:|---|
| MATCH | 0 | Selected observations reproduce under the rule below. |
| DIFFERS | 1 | Check the indicated fields or row counts. Keep both results. |
| UNSUPPORTED | 1 | Resolve incompatible metadata before comparing values. |
| REJECTED | 2 | Check the input revision, structure and fresh receipt path. |

For this direct-expression teaching check only, allow 1e-10 mmHg on pressure and 1e-10 mmHg/s on derivatives and residuals. This fixed allowance accommodates small floating-point differences in trigonometric evaluation. Other fields require exact agreement. This is separate from all sealed research tolerances. It cannot establish scientific accuracy.

Record the checkout commit and command alongside the receipt. A matching digest alone does not identify the reader. Same-host replay and an independent reproduction are separate evidence categories. The tool never attests independence. A failed or unsupported replay remains evidence.
