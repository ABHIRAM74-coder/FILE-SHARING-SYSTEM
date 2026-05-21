const socket = io("http://172.20.10.2:5000");
let activeCode = null;

/* ---------------- ROOM LOGIC ---------------- */

function generateCode() {
    socket.emit("generate_code");
}

socket.on("code_generated", data => {
    activeCode = data.code;
    document.getElementById("codeInput").value = activeCode;
});

function joinRoom() {
    activeCode = document.getElementById("codeInput").value;
    socket.emit("join_room", { code: activeCode });
}

socket.on("joined_room", data => {
    document.getElementById("status").innerText = data.msg;
});

/* ---------------- BASE64 HELPERS ---------------- */

function bufferToBase64(buffer) {
    let bytes = new Uint8Array(buffer);
    let binary = "";
    for (let b of bytes) binary += String.fromCharCode(b);
    return window.btoa(binary);
}

function base64ToBuffer(b64) {
    let binary = window.atob(b64);
    let bytes = new Uint8Array(binary.length);
    for (let i = 0; i < binary.length; i++) {
        bytes[i] = binary.charCodeAt(i);
    }
    return bytes.buffer;
}

/* ---------------- PASSWORD HELPERS ---------------- */

function generateRandomPassword(length = 8) {
    const chars =
        "ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz23456789@#";
    let password = "";
    for (let i = 0; i < length; i++) {
        password += chars.charAt(Math.floor(Math.random() * chars.length));
    }
    return password;
}

async function hashPassword(password) {
    const encoder = new TextEncoder();
    const data = encoder.encode(password);
    const hash = await crypto.subtle.digest("SHA-256", data);
    return Array.from(new Uint8Array(hash))
        .map(b => b.toString(16).padStart(2, "0"))
        .join("");
}

/* ---------------- FILE SEND (PC1 → PC2) ---------------- */

async function sendFile() {
    let file = document.getElementById("sendFile").files[0];
    if (!file) return alert("Choose a file!");

    // 🔐 auto-generate password
    let password = generateRandomPassword(8);
    let passwordHash = await hashPassword(password);

    // show password to sender
    alert(
        "🔐 File Password (share with receiver):\n\n" +
        password
    );

    let buffer = await file.arrayBuffer();
    let b64 = bufferToBase64(buffer);

    socket.emit("send_file", {
        code: activeCode,
        filename: file.name,
        filetype: file.type,
        data: b64,
        passwordHash: passwordHash
    });

    document.getElementById("progress").style.width = "100%";
}

/* ---------------- FILE REPLY (PC2 → PC1) ---------------- */

async function sendReply() {
    let file = document.getElementById("replyFile").files[0];
    if (!file) return alert("Choose reply file!");

    let buffer = await file.arrayBuffer();
    let b64 = bufferToBase64(buffer);

    socket.emit("send_file_back", {
        code: activeCode,
        filename: file.name,
        filetype: file.type,
        data: b64
    });
}

/* ---------------- RECEIVE FILE (PASSWORD PROTECTED) ---------------- */

socket.on("receive_file", async data => {
    let entered = prompt("🔐 Enter file password:");

    if (!entered) {
        alert("Password required!");
        return;
    }

    let enteredHash = await hashPassword(entered);

    if (enteredHash !== data.passwordHash) {
        alert("❌ Wrong password. File access denied.");
        return;
    }

    let buffer = base64ToBuffer(data.data);
    saveToDisk(buffer, data.filename);
});

/* ---------------- RECEIVE REPLY FILE ---------------- */

socket.on("receive_file_back", data => {
    let buffer = base64ToBuffer(data.data);
    saveToDisk(buffer, data.filename);
});

/* ---------------- SAVE FILE ---------------- */

function saveToDisk(buffer, filename) {
    let blob = new Blob([buffer]);
    let url = URL.createObjectURL(blob);

    let a = document.createElement("a");
    a.href = url;
    a.download = filename;
    a.click();
}

/* ---------------- CHAT FEATURE ---------------- */

function sendMessage() {
    let input = document.getElementById("chatInput");
    let message = input.value.trim();
    if (!message) return;

    socket.emit("send_message", {
        code: activeCode,
        message: message,
        sender: "User"
    });

    input.value = "";
}

socket.on("receive_message", data => {
    let chatBox = document.getElementById("chatBox");

    let msg = document.createElement("div");
    msg.innerHTML = `<b>${data.sender}:</b> ${data.message}`;
    msg.style.margin = "5px 0";

    chatBox.appendChild(msg);
    chatBox.scrollTop = chatBox.scrollHeight;
});
