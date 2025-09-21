import socket
import threading
import time

HOST = "127.0.0.1"
PORT = 5050

store = {}
start_time = time.time()

def handle_client(conn, addr):
    print(f"[NEW CONNECTION] {addr}")
    with conn:
        while True:
            data = conn.recv(1024).decode("utf-8")
            if not data:
                break

            line = data.strip()
            print(f"[RECV] {line}")

            parts = line.split(" ", 2)
            if len(parts) < 2 or not parts[0].startswith("KV/1.0"):
                conn.sendall(b"426 UPGRADE_REQUIRED\n")
                continue

            version, cmd = parts[0], parts[1]
            args = parts[2] if len(parts) > 2 else ""

            if cmd == "PUT":
                if " " not in args:
                    conn.sendall(b"400 BAD_REQUEST\n")
                    continue
                key, value = args.split(" ", 1)
                created = key not in store
                store[key] = value
                if created:
                    conn.sendall(b"201 CREATED\n")
                else:
                    conn.sendall(b"200 OK\n")

            elif cmd == "GET":
                key = args.strip()
                if key in store:
                    conn.sendall(f"200 OK {store[key]}\n".encode())
                else:
                    conn.sendall(b"404 NOT_FOUND\n")

            elif cmd == "DEL":
                key = args.strip()
                if key in store:
                    del store[key]
                    conn.sendall(b"204 NO_CONTENT\n")
                else:
                    conn.sendall(b"404 NOT_FOUND\n")

            elif cmd == "STATS":
                uptime = int(time.time() - start_time)
                conn.sendall(f"200 OK keys={len(store)} uptime={uptime}s\n".encode())

            elif cmd == "QUIT":
                conn.sendall(b"200 OK bye\n")
                break
            else:
                conn.sendall(b"400 BAD_REQUEST\n")

def start_server():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind((HOST, PORT))
        s.listen()
        print(f"[LISTENING] Server on {HOST}:{PORT}")
        while True:
            conn, addr = s.accept()
            thread = threading.Thread(target=handle_client, args=(conn, addr))
            thread.start()

if __name__ == "__main__":
    start_server()

