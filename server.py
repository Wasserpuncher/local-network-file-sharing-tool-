import os
import socket
import tempfile


def receive_file(conn):
    with conn.makefile('rb') as stream, tempfile.TemporaryDirectory(dir='.') as directory:
        header = stream.read(12)
        if len(header) != 12 or header[:4] != b'FS01':
            raise ValueError('Missing or invalid file header.')
        expected = int.from_bytes(header[4:], 'big')
        received = 0
        partial = os.path.join(directory, 'partial')
        with open(partial, 'xb') as file:
            while True:
                data = stream.read(1024)
                if not data:
                    break
                received += len(data)
                if received > expected:
                    raise ValueError('Received more data than expected.')
                file.write(data)
        if received != expected:
            raise ValueError('Incomplete file transfer.')

        # Publish only a complete file. A hard link cannot replace an existing name.
        index = 0
        while True:
            name = 'received_file' if index == 0 else f'received_file.{index}'
            try:
                os.link(partial, name)
                return name
            except FileExistsError:
                index += 1


def start_server(host='0.0.0.0', port=5001):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server_socket:
        server_socket.bind((host, port))
        server_socket.listen(1)
        print(f'Server listening on {host}:{port}')
        conn, addr = server_socket.accept()
        with conn:
            print(f'Connection from {addr} has been established!')
            try:
                name = receive_file(conn)
            except (OSError, ValueError) as error:
                print(f'File transfer failed: {error}')
                return
            print(f'File received successfully! Saved as {name}.')
            try:
                conn.sendall(b'OK')
            except OSError as error:
                print(f'Could not confirm receipt to sender: {error}')

if __name__ == '__main__':
    start_server()
