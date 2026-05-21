from flask import Flask
from flask_socketio import SocketIO, join_room, emit
from crypto_utils import AES256
from code_generator import generate_code
from file_manager import FileManager
import colorama

colorama.init()

app = Flask(__name__)
socketio = SocketIO(app, cors_allowed_origins="*")

# Stores ROOM → AES Key mapping
active_rooms = {}

@app.route("/")
def home():
    return "🔥 WormholeX Backend Running"

# Generate share code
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

# Join room
@socketio.on("join_room")
def handle_join(data):
    code = data["code"]
    join_room(code)

    print(colorama.Fore.CYAN + f"[+] Client joined room {code}")

    emit("joined_room", {
        "msg": f"✔ Joined secure room: {code}"
    }, room=code)

# PC1 → PC2
@socketio.on("send_file")
def handle_send_file(data):
    code = data["code"]
    encrypted = data["encrypted"]

    print(colorama.Fore.YELLOW + f"[>] File sent from PC1 → Room {code}")

    emit("receive_file", {
        "encrypted": encrypted
    }, room=code, include_self=False)

# PC2 → PC1
@socketio.on("send_file_back")
def handle_send_file_back(data):
    code = data["code"]
    encrypted = data["encrypted"]

    print(colorama.Fore.MAGENTA + f"[<] File sent from PC2 → Room {code}")

    emit("receive_file_back", {
        "encrypted": encrypted
    }, room=code, include_self=False)

if __name__ == "__main__":
    print(colorama.Fore.GREEN + "🔥 WormholeX Server started at http://0.0.0.0:5000")
    socketio.run(app, host="0.0.0.0", port=5000)
