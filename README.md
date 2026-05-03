# Distributed Counter System — Step-by-Step Explanation

## 1. What this project does

The **Distributed Counter System** is a client-server application where:

- A **server** keeps a single shared integer counter in memory.
- Multiple **clients** can connect over TCP and request operations (`INCREMENT`, `DECREMENT`, `RESET`, `GET`).
- After every update, the server replies with the new value and optionally **broadcasts** it to all connected clients so every GUI stays in sync.

---

## 2. Architecture overview

| Component | Role |
|-----------|------|
| `server.py` | Listens on a TCP port, accepts connections, and spawns one thread per client. |
| `client.py` | Console-based client for quick manual testing. |
| `client_gui.py` | Tkinter GUI client with buttons and a live counter display. |

**Key design choice:** Each client connection runs in its own thread so the server never blocks while waiting for one client.

---

## 3. How the synchronization works

### Why do we need a Lock?

Python threads share the same memory space. The server’s `counter` variable is **global and shared** across all client threads.

If two clients send `INCREMENT` at the exact same time, this dangerous interleaving can happen:

```
Thread A reads counter = 5
Thread B reads counter = 5
Thread A computes 5 + 1 = 6
Thread B computes 5 + 1 = 6
Thread A writes counter = 6
Thread B writes counter = 6
```

**Result:** Two increments happened, but the counter only grew by **1**. This is called a **race condition**.

### How `threading.Lock` solves it

```python
counter_lock = threading.Lock()

with counter_lock:
    counter += 1
    new_value = counter
```

- Only **one thread** at a time can enter the `with` block.
- The other threads wait their turn automatically.
- This makes the read-modify-write sequence **atomic**, so increments never get lost.

> **In short:** The Lock turns a dangerous shared resource into a safely queued one.

---

## 4. How to run the system

### Step 1 — Start the server

Open a terminal and run:

```bash
python server.py
```

You should see:
```
[SERVER] Listening on 0.0.0.0:5000
[SERVER] Press Ctrl+C to stop
```

### Step 2 — Run a client (choose one)

**Console client:**
```bash
python client.py
```
Then type commands like `INCREMENT`, `DECREMENT`, `RESET`, `GET`, or `quit`.

Or send a single command directly:
```bash
python client.py INCREMENT
```

**GUI client:**
```bash
python client_gui.py
```
A window appears with buttons and a live counter label.

### Step 3 — Test concurrency

Open **multiple** terminals and run `client.py` or `client_gui.py` in each. Rapidly click Increment in several GUIs at once. The server’s Lock guarantees the counter stays correct, and broadcast messages keep every GUI synchronized.

---

## 5. Code map

| File | What to look at |
|------|-----------------|
| `server.py` | `counter_lock`, `handle_client()`, `broadcast()` |
| `client.py` | `send_command()`, `interactive_client()` |
| `client_gui.py` | `listen()` thread, `process_message()`, Tkinter layout |

---

## 6. Quick FAQ

**Q: What happens if I open 10 clients and click Increment simultaneously?**
A: The Lock serializes the 10 updates one-by-one. Each client receives the correct, sequential value. No increments are lost.

**Q: Why is there a separate thread for each client?**
A: `socket.recv()` blocks until data arrives. If the server used only one thread, a slow or idle client would freeze the entire server for everyone else.

**Q: Can the counter go negative?**
A: Yes. The `DECREMENT` command intentionally allows negative values. If you want to prevent that, add a simple check inside the Lock block.

**Q: Does the counter survive server restarts?**
A: No — it lives only in RAM. Making it persistent is a natural extension exercise (e.g., write to a file on every update).
