# 60 · AI backends: agents, tools and MCP

> **In one minute:** An **agent** is a loop: the model chooses a tool, *your code* runs it, the model sees the result and chooses again. **MCP** is a standard plug, so that any AI app can use your tools. Your job is to make the loop limited, checked and visible.

<details><summary><b>বাংলায় সহজ করে</b></summary>

**Agent** কে একজন নতুন সহকারী ভাবো। সে নিজে ভাবে কী করবে, কিন্তু চাবি তোমার হাতে। সে বলে "order 981 দেখতে চাই", তোমার **code** দেখে অনুমতি আছে কিনা, তারপর দেখায়।

সহকারীকে সীমা দাও: সর্বোচ্চ কয়টা ধাপ, কত টাকা, কোন কোন ঘরে ঢুকতে পারবে। টাকা ফেরত দেওয়া বা মুছে ফেলার মতো কাজে আগে **মানুষের অনুমতি** নাও।

**MCP** হলো USB port এর মতো। আগে প্রতি যন্ত্রের আলাদা তার লাগত, এখন একটাই standard। তোমার tool একবার MCP তে বানালে অনেক AI app সেটা ব্যবহার করতে পারে।
</details>

## The agent loop

```mermaid
flowchart LR
    Q[Task] --> M[Model]
    M -->|wants a tool| C{Your code:<br/>known? valid? allowed?}
    C -->|yes| T[Run it] --> M
    C -->|risky| H[Ask a person] --> T
    C -->|no| M
    M -->|finished| A[Answer]
```

If you can write the steps down in advance, write normal code and call the model only where language is needed. That's cheaper, faster and easier to test. Use an agent when the steps really depend on what is found.

## Good tools

- A clear name and description. The model reads them like a new colleague would.
- Few parameters, strict types; return only what's needed
- Errors that help: "order_id must be a number like 981", not "error 500"
- **The user's identity comes from your session, never from the model's arguments**
- Tools that change something: idempotent, and with a person's confirmation when it can't be undone

## Limits you must set

Steps · total time · tokens and money per task and per user · result size · parallel runs. Without them, a small misunderstanding becomes a big bill.

## MCP: Model Context Protocol

A **host** (AI app) connects through a **client** to your **server**, which offers:

| | Who decides to use it |
|---|---|
| **Tools:** actions | the model |
| **Resources:** data to read | the app |
| **Prompts:** ready-made templates | the user |

It uses JSON-RPC, either over **stdio** (a local program) or **Streamable HTTP** (a remote service).

```python
from mcp.server import MCPServer          # package `mcp`, version 2

server = MCPServer("shop")

@server.tool()
def get_order(order_id: int) -> str:
    """Read the status of one order."""
    ...
```

⚠️ Many tutorials write `from mcp.server.fastmcp import FastMCP`. That's version 1 of the SDK. In version 2 the class is called `MCPServer`. There's also a separate package named `fastmcp`.

A remote server needs login (OAuth), like any API. Treat other people's MCP servers like any foreign code: their tool descriptions reach your model and can contain instructions.

## The "lethal trifecta"

An agent that has (1) access to **private data**, (2) contact with **untrusted text** and (3) a way to **send data out** can be tricked into leaking. Take away at least one of the three.

## Running it in production

- **Long work:** agent tasks take minutes. Use a job queue, save each step, and be able to continue after a restart.
- **Observability:** save every step: model, tokens, tool, arguments (without secrets), time. You can't debug an agent from its last answer.
- **Evals:** 20–50 real tasks. Check the *result* ("was the order cancelled?"), not the exact words. Run them for each change of prompt or model.
- **AI gateway:** one place for keys, limits, fallbacks and costs
- **Caching:** prompt caching for long, repeated beginnings
- **Chunking for RAG:** split documents by headings, keep the source, and combine word search with vector search (lesson 34)

## Example

[`example.py`](example.py): an MCP server with permission checks, tested in memory, and an agent loop with limits and a person's approval. The "model" is a small script, so it runs without a key.

## Exercise

Give the loop a **budget**: each step costs tokens, and it must stop before the limit and say so.

Tried it yourself? → [Solution](../../solutions/60_agent_budget.py)

## Check yourself

1. A tool has the parameter `user_id`, filled in by the model. What's the danger?
2. When is normal code better than an agent?

<details><summary>Answers</summary>

1. The model can be tricked into using somebody else's id. Take it from the session.
2. When you know the steps in advance.
</details>

**Next:** [61 · Files, batches and data pipelines](../61-batch-and-data-pipelines/README.md)
