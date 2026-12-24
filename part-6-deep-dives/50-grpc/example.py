"""A real gRPC server and client in one file. The code is generated from stock.proto."""

import asyncio
import json
import sys
import tempfile
from pathlib import Path

import grpc
from grpc_tools import protoc

# In a project you run this command once and commit the result, or run it in the build.
folder = Path(__file__).parent
output = tempfile.mkdtemp()
arguments = ["", f"-I{folder}", f"--python_out={output}", f"--grpc_python_out={output}"]
assert protoc.main([*arguments, str(folder / "stock.proto")]) == 0
sys.path.insert(0, output)

import stock_pb2  # noqa: E402
import stock_pb2_grpc  # noqa: E402

STOCK = {7: 5}


class StockService(stock_pb2_grpc.StockServicer):
    async def Get(self, request, context):  # noqa: N802 - the name comes from the contract
        if request.product_id == 99:
            await asyncio.sleep(5)  # a very slow product
        if request.product_id not in STOCK:
            await context.abort(grpc.StatusCode.NOT_FOUND, "no such product")
        return stock_pb2.GetReply(product_id=request.product_id, quantity=STOCK[request.product_id])

    async def Watch(self, request, context):  # noqa: N802
        for quantity in (5, 4, 3):
            yield stock_pb2.GetReply(product_id=request.product_id, quantity=quantity)


async def main() -> None:
    server = grpc.aio.server()
    stock_pb2_grpc.add_StockServicer_to_server(StockService(), server)
    port = server.add_insecure_port("127.0.0.1:0")  # real use: TLS credentials
    await server.start()

    async with grpc.aio.insecure_channel(f"127.0.0.1:{port}") as channel:
        stock = stock_pb2_grpc.StockStub(channel)

        reply = await stock.Get(stock_pb2.GetRequest(product_id=7), timeout=2)
        print("quantity:", reply.quantity)
        assert reply.quantity == 5

        for product_id, expected in ((1, "NOT_FOUND"), (99, "DEADLINE_EXCEEDED")):
            try:
                await stock.Get(stock_pb2.GetRequest(product_id=product_id), timeout=0.3)
                raise AssertionError("should fail")
            except grpc.aio.AioRpcError as error:
                print(f"product {product_id}:", error.code().name)
                assert error.code().name == expected

        stream = stock.Watch(stock_pb2.GetRequest(product_id=7), timeout=2)
        quantities = [reply.quantity async for reply in stream]
        print("live stock:", quantities)
        assert quantities == [5, 4, 3]
    await server.stop(grace=1)

    binary = stock_pb2.GetReply(product_id=7, quantity=5).SerializeToString()
    text = json.dumps({"product_id": 7, "quantity": 5}).encode()
    print(f"the same data: Protobuf {len(binary)} bytes, JSON {len(text)} bytes")
    assert len(binary) == 4


asyncio.run(main())
