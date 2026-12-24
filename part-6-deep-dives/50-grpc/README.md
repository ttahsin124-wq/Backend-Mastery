# 50 · gRPC and Protocol Buffers

> **In one minute:** You describe functions and messages in a `.proto` file. A tool writes the client and server code for you, in any language. Messages are small binary data over HTTP/2. Use it **between your own services**, not for browsers.

<details><summary><b>বাংলায় সহজ করে</b></summary>

gRPC এ অন্য computer এর function কে নিজের function এর মতো ডাকা যায়। দুই পক্ষ আগে একটা **চুক্তিপত্র** (`.proto` ফাইল) লেখে: কোন function আছে, কী দিতে হবে, কী পাবে। সেই চুক্তি থেকে code নিজে নিজে তৈরি হয়।

প্রতিটি field এর একটা **নম্বর** আছে। তারে পাঠানোর সময় নাম নয়, এই নম্বর যায়, তাই ছোট আর দ্রুত। এজন্য নম্বর **কখনো বদলাবে না বা আবার ব্যবহার করবে না**, নাহলে পুরোনো program ভুল বুঝবে।

Browser সরাসরি gRPC বলতে পারে না, তাই বাইরের জন্য REST ই ভালো।
</details>

## The contract

```protobuf
syntax = "proto3";
package shop.v1;

service Stock {
  rpc Get (GetRequest) returns (GetReply);
  rpc Watch (GetRequest) returns (stream GetReply);   // server streaming
}
message GetRequest { int64 product_id = 1; }
message GetReply   { int64 product_id = 1; int32 quantity = 2; }
```

```bash
python -m grpc_tools.protoc -I. --python_out=. --grpc_python_out=. stock.proto
```

## Four kinds of calls

Unary (one question, one answer) · server streaming · client streaming · both ways.

## Changing a contract safely

- ✅ Add a new field with a **new number**. Old programs ignore it.
- ✅ Stop using a field and write `reserved 3;`
- ❌ Change a number, or change a type
- ❌ Reuse an old number

In proto3, a missing number field arrives as `0`. If you must tell "zero" from "not sent", write `optional`.

## Rules for real use

- **Always set a deadline** (`timeout=2`). The server can see it and stop working. By default there is none!
- **Errors** have their own codes: `NOT_FOUND`, `INVALID_ARGUMENT`, `UNAVAILABLE` (may retry), `DEADLINE_EXCEEDED`, `UNAUTHENTICATED`, `PERMISSION_DENIED`…
- **Metadata** = headers: tokens, request ids. **Interceptors** = middleware.
- **Load balancing:** one HTTP/2 connection stays open for a long time, so a layer-4 balancer sends everything to one server. Use a layer-7 balancer or balance in the client.
- Create **one channel** and reuse it.
- Use TLS, or mTLS, outside of a safe test.

## Compare

| | REST + JSON | gRPC | GraphQL |
|---|---|---|---|
| Contract | OpenAPI (optional) | `.proto` (required) | Schema (required) |
| Browser | ✅ | needs gRPC-Web | ✅ |
| Read by humans | ✅ | ❌ | ✅ |
| Streaming | SSE, WebSocket | ✅ built in | subscriptions |
| Best for | Public APIs | Internal services | Many different screens |

**JSON-RPC** is a simpler relative: function calls written as JSON. MCP uses it (lesson 60).

## Example

[`example.py`](example.py) generates the code, starts a real server, and shows a call, an error code, a deadline and streaming. It needs `grpcio` and `grpcio-tools`, which are in `requirements.txt`.

## Exercise

Add `Reserve(product_id, quantity)`, which returns `FAILED_PRECONDITION` when there isn't enough stock.

Tried it yourself? → [Solution](../../solutions/50_grpc_reserve.py)

## Check yourself

1. Why must you never reuse the number of a deleted field?
2. All traffic goes to one of your three gRPC servers. Why?

<details><summary>Answers</summary>

1. Old programs or stored messages would read the new data with the old meaning.
2. The long-lived connection was balanced once, at layer 4.
</details>

**Next:** [51 · Event-driven systems](../51-event-driven-systems/README.md)
