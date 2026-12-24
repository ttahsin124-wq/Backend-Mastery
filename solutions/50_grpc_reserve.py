"""Lesson 50: Reserve() answers FAILED_PRECONDITION when the stock is too small."""

import asyncio
import sys
import tempfile
from pathlib import Path

import grpc
from grpc_tools import protoc

PROTO = """
syntax = "proto3";
package shop.v2;
service Warehouse { rpc Reserve (ReserveRequest) returns (ReserveReply); }
message ReserveRequest { int64 product_id = 1; int32 quantity = 2; }
message ReserveReply { int32 left = 1; }
"""
folder = tempfile.mkdtemp()
(Path(folder) / "warehouse.proto").write_text(PROTO)
options = [f"-I{folder}", f"--python_out={folder}", f"--grpc_python_out={folder}"]
assert protoc.main(["", *options, "warehouse.proto"]) == 0
sys.path.insert(0, folder)

import warehouse_pb2 as messages  # noqa: E402
import warehouse_pb2_grpc as service  # noqa: E402

stock = {7: 5}


class Warehouse(service.WarehouseServicer):
    async def Reserve(self, request, context):  # noqa: N802
        if request.quantity <= 0:  # the REQUEST is wrong; also catches a forgotten field (0)
            await context.abort(grpc.StatusCode.INVALID_ARGUMENT, "quantity must be positive")
        left = stock.get(request.product_id, 0) - request.quantity
        if left < 0:  # the request is fine, but the SITUATION doesn't allow it
            await context.abort(grpc.StatusCode.FAILED_PRECONDITION, "not enough stock")
        stock[request.product_id] = left  # with a database: one conditional UPDATE (lesson 16)
        return messages.ReserveReply(left=left)


async def main() -> None:
    server = grpc.aio.server()
    service.add_WarehouseServicer_to_server(Warehouse(), server)
    port = server.add_insecure_port("127.0.0.1:0")
    await server.start()
    async with grpc.aio.insecure_channel(f"127.0.0.1:{port}") as channel:
        client = service.WarehouseStub(channel)

        async def reserve(quantity: int) -> str:
            request = messages.ReserveRequest(product_id=7, quantity=quantity)
            try:
                return f"left {(await client.Reserve(request, timeout=2)).left}"
            except grpc.aio.AioRpcError as error:
                return error.code().name

        answers = [await reserve(quantity) for quantity in (3, 3, 0)]
    await server.stop(grace=1)
    print(answers)
    assert answers == ["left 2", "FAILED_PRECONDITION", "INVALID_ARGUMENT"]


asyncio.run(main())
