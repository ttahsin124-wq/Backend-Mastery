"""A web server made from a raw TCP socket: no framework, only text."""

import socket
import threading


def serve_one_request(server: socket.socket) -> None:
    connection, _address = server.accept()  # wait until somebody connects
    with connection:
        request_text = connection.recv(4096).decode()
        first_line = request_text.splitlines()[0]
        print("SERVER got:", first_line)

        method, path, _version = first_line.split(" ")
        body = f"You used {method} on {path}"
        # An HTTP response is: status line, headers, EMPTY LINE, body.
        response = (
            "HTTP/1.1 200 OK\r\n"
            "Content-Type: text/plain\r\n"
            f"Content-Length: {len(body.encode())}\r\n"
            "\r\n"
            f"{body}"
        )
        connection.sendall(response.encode())


with socket.socket() as server:
    server.bind(("127.0.0.1", 0))  # port 0 = "give me any free port"
    server.listen()
    port = server.getsockname()[1]
    worker = threading.Thread(target=serve_one_request, args=(server,))
    worker.start()

    # Now play the browser: connect and type an HTTP request by hand.
    with socket.create_connection(("127.0.0.1", port)) as client:
        client.sendall(b"GET /hello HTTP/1.1\r\nHost: localhost\r\n\r\n")
        reply = client.recv(4096).decode()
    worker.join()

print("CLIENT got:\n" + reply)
assert reply.startswith("HTTP/1.1 200 OK")
assert reply.endswith("You used GET on /hello")
