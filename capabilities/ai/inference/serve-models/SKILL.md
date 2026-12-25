---
name: serve-models
description: "Puts language models into service and controls their access: engine, sizing, quantisation, gateway with keys, budgets, routing and fallbacks, and tuning by measurement. Use it for vLLM, SGLang, llama.cpp, Ollama, Triton or NIM, and for gateways such as LiteLLM, Bifrost or Envoy (LLM gateway, inference gateway, model serving, GPU, latency, throughput)."
---

# Serve models and govern their use

Three separate decisions: the **engine** that computes, the **gateway** that governs and the **model**. Mixing them makes changing any of them expensive.

## 1. Do you need to serve it yourself?

Yes for private data, constant volume, latency or offline use. If not, a paid interface behind a gateway is cheaper and easier. Calculate with real hours of use: an idle GPU is paid too.

## 2. Size it

- **Memory** = weights (parameters × bytes per parameter) + KV cache (grows with context × simultaneous users) + margin.
- **Reading the prompt** depends on computation; **writing** depends on memory bandwidth.
- Write the target: users at once, input and output lengths, time to first token and between tokens at p95.

| Situation | Start with |
|---|---|
| One person or little hardware | llama.cpp or Ollama |
| Several users on GPU | vLLM or SGLang |
| Specific hardware and maximum performance | The manufacturer's engine |
| Several nodes | The above with a distributor that knows the cache |

Pin versions of engine, driver, model (commit) and template. A wrong conversation template looks like a bad model.

## 3. Tune by measuring

1. Baseline with load **like yours**: lengths, repeated prefixes, bursts.
2. Calculate the theoretical ceiling. If you are close, stop.
3. Change **one** thing: batch, cached prefixes, parallelism, quantisation, speculative decoding.
4. Measure again, alternating the order, and keep it only if it improves beyond the noise.
5. **Check quality** with your cases after quantising or changing engine. Fast and wrong is worse.

Give throughput and latency together, with the load. One without the other means nothing.

## 4. The gateway

One address for applications, whatever is behind.

- **Identity:** one key per application or person, with an expiry. Provider keys live only in the gateway.
- **Limits:** budget, requests and models per team. The hard cap is applied before spending.
- **Routes** by task, cost and **data classification**. Start with a fixed rule.
- **Fallback:** only between models that passed the same tests and may see the same data. With a retry limit and a circuit breaker, so a failure does not multiply spend.
- **Cache** of answers only when it cannot cross users.
- **Log** of who, model, tokens, cost and result. Content, not by default.

It is a single point of failure and holds every key: update it, isolate it, and have a tested way of working without it.

## 5. Operate

Watch the queue, KV cache use, errors, first token and spend. Scale by queue, not by GPU use, which is almost always high. Loading a model takes minutes: keep one ready. Deploy the new version to a small share, compare and expand.

Never leave an engine open to the network: many come without authentication. Load weights in formats that do not run code, from their origin and with their digest checked. Look at the model's licence as you would any dependency's.
