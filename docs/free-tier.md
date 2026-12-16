# Free-tier configuration

Create a Groq account at https://console.groq.com/keys and check your organization is on Free. Do not upgrade or enable paid billing. Store the key only in environment variables or a hosting secret manager. The two candidate models are openai/gpt-oss-20b and openai/gpt-oss-120b, both documented to support strict structured output. Availability and quota vary.

Set AI_PROVIDER=groq, GROQ_API_KEY and AI_MODEL=openai/gpt-oss-20b. Run python app.py. Run python tests/benchmark.py --live --models openai/gpt-oss-20b,openai/gpt-oss-120b --limit 3 --delay 12 for a pilot. Inspect live_benchmark.json, verify each output and account limits before a full run. Remove --limit to evaluate 26 cases per model. Delay is a throttle, not a quota guarantee. API failures are recorded, not automatically retried or routed to OpenAI. Zero token rates are an assumption for free-plan usage; actual billing is not verified. Use synthetic data only.

Hosting: manually choose a free Docker web service if available, not the starter Blueprint. Configure DEMO_PASSWORD, AI_PROVIDER, GROQ_API_KEY, AI_MODEL and DB_PATH=/tmp/sales.db. Ephemeral storage and sleeping workers limit persistence and scheduling. No external deployment or live Groq call is verified yet.
