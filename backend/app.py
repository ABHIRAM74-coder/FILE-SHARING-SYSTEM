from flask import Flask
from flask_socketio import SocketIO, join_room, emit
from crypto_utils import AES256
from code_generator import generate_code
from file_manager import FileManager
import colorama

colorama.init()

app = Flask(__name__)
socketio = SocketIO(
    app,
    cors_allowed_origins="*",
    max_http_buffer_size=300 * 1024 * 1024  
)


active_rooms = {}

@app.route("/")
def home():
    return "🔥 WormholeX Backend Running"

# ---------------- ORIGINAL CODE (UNCHANGED) ----------------

@socketio.on("generate_code")
def handle_generate():
    code = generate_code()
    aes = AES256()
    active_rooms[code] = aes.key

    print(colorama.Fore.GREEN + f"[+] Room Created: {code}")

    emit("code_generated", {
        "code": code,
        "aes_key": aes.key.hex()
    })

@socketio.on("join_room")
def handle_join(data):
    code = data["code"]
    join_room(code)

    print(colorama.Fore.CYAN + f"[+] Client joined room {code}")

    emit("joined_room", {
        "msg": f"✔ Joined secure room: {code}"
    }, room=code)

@socketio.on("send_file")
def handle_send_file(data):
    code = data["code"]
    print(colorama.Fore.YELLOW + f"[>] File sent from PC1 → Room {code}")
    emit("receive_file", data, room=code, include_self=False)

@socketio.on("send_file_back")
def handle_send_file_back(data):
    code = data["code"]
    print(colorama.Fore.MAGENTA + f"[<] File sent from PC2 → Room {code}")
    emit("receive_file_back", data, room=code, include_self=False)

# ---------------- 🔐 ADDED CODE (SECURE MODE) ----------------

@socketio.on("send_secure_file")
def handle_send_secure_file(data):
    code = data["code"]
    print(colorama.Fore.RED + f"[🔐] Secure file sent → Room {code}")
    emit("receive_secure_file", data, room=code, include_self=False)

@socketio.on("send_secure_file_back")
def handle_send_secure_file_back(data):
    code = data["code"]
    print(colorama.Fore.RED + f"[🔐] Secure reply sent → Room {code}")
    emit("receive_secure_file_back", data, room=code, include_self=False)
# ---------------- CHAT FEATURE ----------------

@socketio.on("send_message")
def handle_send_message(data):
    code = data["code"]
    message = data["message"]
    sender = data.get("sender", "Anonymous")

    print(colorama.Fore.BLUE + f"[CHAT] {sender} → Room {code}: {message}")

    emit("receive_message", {
        "sender": sender,
        "message": message
    }, room=code)


# ------------------------------------------------------------

if __name__ == "__main__":
    print(colorama.Fore.GREEN + "🔥 WormholeX Server started at http://0.0.0.0:5000")
    socketio.run(app, host="0.0.0.0", port=5000)
