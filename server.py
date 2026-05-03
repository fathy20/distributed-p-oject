import socket
import threading
from datetime import datetime

# -------------------------------
# Data Storage
# -------------------------------
attendance = {
    "L1": [],
    "L2": [],
    "T1-1": [],
    "T1-2": [],
    "T2-1": [],
    "T2-2": [],
}

lock = threading.Lock()

# -------------------------------
def handle_client(conn, addr):
    print(f"[+] Connected: {addr}")

    try:
        while True:
            data = conn.recv(1024).decode().strip()
            if not data:
                break

            print(f"[DATA] {data}")  # debug

            # -------------------------------
            # MARK ATTENDANCE
            # -------------------------------
            if data.startswith("MARK:"):
                parts = data.split(":")

                # expected: MARK:group:id:name
                if len(parts) != 4:
                    conn.send(b"ERROR\n")
                    continue

                _, group, sid, name = parts
                today = datetime.now().strftime("%Y-%m-%d")

                with lock:
                    already = any(
                        x["id"] == sid and x["date"] == today
                        for x in attendance[group]
                    )

                    if already:
                        count = len(attendance[group])
                        conn.send(f"DUPLICATE:{count}\n".encode())
                    else:
                        attendance[group].append({
                            "id": sid,
                            "name": name,
                            "date": today
                        })
                        count = len(attendance[group])
                        conn.send(f"SUCCESS:{count}\n".encode())

            # -------------------------------
            # GET COUNT
            # -------------------------------
            elif data.startswith("GET:"):
                parts = data.split(":")
                if len(parts) != 2:
                    conn.send(b"ERROR\n")
                    continue

                _, group = parts

                with lock:
                    count = len(attendance[group])

                conn.send(f"SUCCESS:{count}\n".encode())

            # -------------------------------
            # ADMIN VIEW (WITH DATE)
            # -------------------------------
            elif data.startswith("ADMIN:"):
                parts = data.split(":")

                # expected: ADMIN:group:date
                if len(parts) != 3:
                    conn.send(b"ERROR\n")
                    continue

                _, group, req_date = parts

                with lock:
                    entries = [
                        f"{x['name']}|{x['id']}"
                        for x in attendance[group]
                        if x["date"] == req_date
                    ]

                result = ",".join(entries)
                conn.send(f"LIST:{result}\n".encode())

            else:
                conn.send(b"ERROR\n")

    except Exception as e:
        print("ERROR:", e)

    finally:
        conn.close()
        print(f"[-] Disconnected: {addr}")


# -------------------------------
def start_server():
    server = socket.socket()
    server.bind(("0.0.0.0", 5000))
    server.listen()

    print("[SERVER] Running on port 5000...")

    while True:
        conn, addr = server.accept()

        threading.Thread(
            target=handle_client,
            args=(conn, addr),
            daemon=True
        ).start()


# -------------------------------
if __name__ == "__main__":
    start_server()