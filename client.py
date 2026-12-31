import socket
import os

def send_file(server_ip, server_port, file_path):
    if not os.path.isfile(file_path):
        print(f"The file {file_path} does not exist.")
        return

    try:
        with open(file_path, 'rb') as file, socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client_socket:
            size = os.fstat(file.fileno()).st_size
            client_socket.connect((server_ip, server_port))
            client_socket.sendall(b'FS01' + size.to_bytes(8, 'big'))
            while True:
                data = file.read(1024)
                if not data:
                    break
                client_socket.sendall(data)
            client_socket.shutdown(socket.SHUT_WR)
            with client_socket.makefile('rb') as reply:
                if reply.read(2) != b'OK':
                    print('The receiver did not confirm the transfer.')
                    return
    except OSError as error:
        print(f'File transfer failed: {error}')
        return
    print('File sent successfully!')

if __name__ == '__main__':
    server_ip = input("Enter the server IP address: ")
    server_port = 5001
    file_path = input("Enter the path of the file to send: ")
    send_file(server_ip, server_port, file_path)
