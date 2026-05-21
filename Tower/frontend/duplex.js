const socket = io("http://10.152.7.157:5000");
let activeCode = null;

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

// PC1 → PC2
async function sendFile() {
    let file = document.getElementById("sendFile").files[0];
    if (!file) return alert("Choose a file!");

    let buffer = await file.arrayBuffer();

    socket.emit("send_file", {
        code: activeCode,
        encrypted: buffer
    });

    document.getElementById("progress").style.width = "100%";
}

// PC2 → PC1
async function sendReply() {
    let file = document.getElementById("replyFile").files[0];
    if (!file) return alert("Choose reply file!");

    let buffer = await file.arrayBuffer();

    socket.emit("send_file_back", {
        code: activeCode,
        encrypted: buffer
    });
}

socket.on("receive_file", data => {
    saveToDisk(data.encrypted, "received_file");
});

socket.on("receive_file_back", data => {
    saveToDisk(data.encrypted, "reply_file");
});

function saveToDisk(buffer, filename) {
    let blob = new Blob([buffer]);
    let url = URL.createObjectURL(blob);

    let a = document.createElement("a");
    a.href = url;
    a.download = filename;
    a.click();
}
