const API_URL = "http://127.0.0.1:8000";
let isEditing = false;


async function sendChat() {

    const input = document.getElementById("chatInput");
    const message = input.value.trim();

    if (!message)
        return;

    const chatMessages =
        document.getElementById("chatMessages");

    chatMessages.innerHTML += `
        <div class="user-message">
            ${message}
        </div>
    `;

    input.value = "";

    chatMessages.innerHTML += `
        <div class="bot-message" id="thinking">
            Thinking...
        </div>
    `;

    chatMessages.scrollTop =
        chatMessages.scrollHeight;

    try {

        const response = await fetch(
            `${API_URL}/chat`,
            {
                method: "POST",
                headers: {
                    "Content-Type":
                        "application/json"
                },
                body: JSON.stringify({
                    message: message
                })
            }
        );

        const data = await response.json();

        document
            .getElementById("thinking")
            .remove();

        chatMessages.innerHTML += `
            <div class="bot-message">
                ${data.reply}
            </div>
        `;

        chatMessages.scrollTop =
            chatMessages.scrollHeight;

    } catch (error) {

        document
            .getElementById("thinking")
            .remove();

        chatMessages.innerHTML += `
            <div class="bot-message">
                Unable to contact assistant.
            </div>
        `;
    }
}


function showToast(message, isError = false) {
    const toast = document.getElementById("toast");
    toast.innerText = message;

    if (isError)
        toast.classList.add("error");
    else
        toast.classList.remove("error");

    toast.classList.add("show");

    setTimeout(() => {
        toast.classList.remove("show");
    }, 3000);
}


async function sendChat() {
    const input = document.getElementById("chatInput");
    const chatBox = document.getElementById("chatBox");
    const message = input.value.trim();

    if (!message) return;

    chatBox.innerText = "Thinking...";
    input.value = "";

    try {
        const res = await fetch(`${API_URL}/chat`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ message })
        });
        const data = await res.json();
        chatBox.innerText = data.reply;
    } catch {
        chatBox.innerText = "Unable to connect to assistant.";
    }
}



async function loadEmployees() {
    try {
        const response = await fetch(`${API_URL}/employee`);
        const employees = await response.json();

        const tbody = document.getElementById("empTable");
        tbody.innerHTML = "";

        employees.forEach(emp => {
            tbody.innerHTML += `
            <tr>
                <td>${emp.id}</td>
                <td>${emp.name}</td>
                <td>${emp.age}</td>
                <td>${emp.salary}</td>
                <td>${emp.designation}</td>
                <td>
                    <button
                        class="edit-btn"
                        onclick="startEdit(${emp.id}, '${emp.name.replace(/'/g, "\\'")}', ${emp.age}, ${emp.salary}, '${emp.designation.replace(/'/g, "\\'")}')">
                        Edit
                    </button>

                    <button
                        class="delete-btn"
                        onclick="deleteEmployee(${emp.id})">
                        Delete
                    </button>
                </td>
            </tr>
            `;
        });

    } catch {
        showToast("Unable to load employees", true);
    }
}

function startEdit(id, name, age, salary, designation) {
    isEditing = true;

    const idInput = document.getElementById("id");
    idInput.value = id;
    idInput.disabled = true; // Prevent changing primary ID during edit

    document.getElementById("name").value = name;
    document.getElementById("age").value = age;
    document.getElementById("salary").value = salary;
    document.getElementById("designation").value = designation;

    document.getElementById("formTitle").innerText = `Edit Employee #${id}`;
    document.getElementById("submitBtn").innerText = "Update Employee";
    document.getElementById("cancelBtn").style.display = "inline-block";

    window.scrollTo({ top: 0, behavior: "smooth" });
}

function resetForm() {
    isEditing = false;

    const idInput = document.getElementById("id");
    idInput.disabled = false;

    document.querySelectorAll("input").forEach(i => i.value = "");

    document.getElementById("formTitle").innerText = "Add Employee";
    document.getElementById("submitBtn").innerText = "Add Employee";
    document.getElementById("cancelBtn").style.display = "none";
}

async function saveEmployee() {
    const employee = {
        id: Number(document.getElementById("id").value),
        name: document.getElementById("name").value,
        age: Number(document.getElementById("age").value),
        salary: Number(document.getElementById("salary").value),
        designation: document.getElementById("designation").value
    };

    if (!employee.id || !employee.name || !employee.age || !employee.salary || !employee.designation) {
        showToast("Please fill all fields", true);
        return;
    }

    const url = isEditing
        ? `${API_URL}/employee/${employee.id}`
        : `${API_URL}/add-employee`;

    const method = isEditing ? "PUT" : "POST";

    try {
        const response = await fetch(url, {
            method: method,
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(employee)
        });

        if (response.ok) {
            showToast(isEditing ? "Employee Updated Successfully" : "Employee Added Successfully");
            resetForm();
            loadEmployees();
        } else {
            showToast(isEditing ? "Unable to update employee" : "Unable to add employee", true);
        }

    } catch {
        showToast("Server Error", true);
    }
}

async function deleteEmployee(id) {
    if (!confirm("Are you sure?"))
        return;

    try {
        const response = await fetch(`${API_URL}/employee/${id}`, {
            method: "DELETE"
        });

        if (response.ok) {
            showToast("Employee Deleted");
            if (isEditing && Number(document.getElementById("id").value) === id) {
                resetForm();
            }
            loadEmployees();
        } else {
            showToast("Delete Failed", true);
        }

    } catch {
        showToast("Server Error", true);
    }
}

const chatToggle = document.getElementById("chat-toggle");
const chatContainer = document.getElementById("chat-container");
const closeChat = document.getElementById("close-chat");
const askBtn = document.getElementById("ask-btn");
const questionInput = document.getElementById("question");
const chatBox = document.getElementById("chat-box");

chatToggle.addEventListener("click", () => {
    chatContainer.classList.toggle("hidden");
});

closeChat.addEventListener("click", () => {
    chatContainer.classList.add("hidden");
});

function addMessage(message, type) {
    const div = document.createElement("div");
    div.className = `message ${type}`;
    div.textContent = message;
    chatBox.appendChild(div);

    chatBox.scrollTop = chatBox.scrollHeight;
}

async function askQuestion() {
    const message = questionInput.value.trim();

    if (!message) return;

    addMessage(message, "user");
    questionInput.value = "";

    try {
        const response = await fetch(
            "http://127.0.0.1:8000/chat",
            {
                method: "POST",
                headers: {
                    "Content-Type":"application/json"
                },
                body: JSON.stringify({
                    message
                })
            }
        );

        const data = await response.json();

        addMessage(data.reply, "bot");
    }
    catch(error){
        addMessage(
            "Unable to connect to server.",
            "bot"
        );
    }
}

askBtn.addEventListener("click", askQuestion);

questionInput.addEventListener("keypress", e => {
    if(e.key === "Enter"){
        askQuestion();
    }
});

window.onload = () => {
    loadEmployees();
};
