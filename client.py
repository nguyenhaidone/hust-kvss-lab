import socket

HOST = "127.0.0.1"
PORT = 5050

def run_client():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.connect((HOST, PORT))
        print("[CONNECTED] Type commands (e.g. KV/1.0 PUT user42 Alice)")
        while True:
            cmd = input("> ")
            if not cmd:
                continue
            s.sendall((cmd + "\n").encode())
            data = s.recv(1024).decode()
            print(f"[SERVER] {data.strip()}")
            if cmd.startswith("KV/1.0 QUIT"):
                break

if __name__ == "__main__":
    run_client()

