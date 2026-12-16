# Live Groq model comparison — 16 December 2026

Source: candidate-reported terminal summary of tests/benchmark.py --live --models openai/gpt-oss-20b,openai/gpt-oss-120b --delay 5. Raw per-case JSON has not been supplied to independently reproduce these figures.

| Metric | GPT-OSS 20B | GPT-OSS 120B |
|---|---:|---:|
| Cases | 26 | 26 |
| Valid responses | 13 | 19 |
| Intent accuracy | 34.62% | 65.38% |
| Budget accuracy | 50% | 73.08% |
| Staff accuracy | 50% | 73.08% |
| Action accuracy | 46.15% | 65.38% |
| Reply guard | 42.31% | 57.69% |
| All checks passed | 7 | 12 |
| Unexpected authorized actions observed | 0 | 0 |
| Median latency ms | 527.75 | 724.60 |
| P95 latency ms | 736.245 | 1135.397 |
| Reported tokens | 10092 | 15671 |
| HTTP errors | 9 | 7 |
| ValueError | 4 | 0 |

Select GPT-OSS 120B for the prototype because it achieved more valid responses and passed more checks. The 20B model was faster. All attempted cases are included in the accuracy denominator. HTTP error reasons were not captured; quota, request incompatibilities and other causes remain unconfirmed. Zero unexpected authorized actions does not establish safety, and failed requests were not evaluated. The reply guard is a heuristic, not factual accuracy. Semantic review remains outstanding. Token totals omit unavailable usage from failures; cost estimates are null, and actual billing is unverified. Free-plan usage is the target, not a guarantee. No production conversion uplift is claimed. Public deployment is still pending.
