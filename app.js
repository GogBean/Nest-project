let askedQuestions = [];
let currentQuestion = "";
let questionCount = 0;
const maxQuestions = 5;

let scores = [];
let feedbackHistory = [];

function addMessage(text, type){

    const chat =
        document.getElementById("chat-window");

    chat.innerHTML += `
        <div class="message ${type}">
            ${text}
        </div>
    `;

    chat.scrollTop =
        chat.scrollHeight;
}

async function startInterview() {

    const role =
        document.getElementById("role").value;

    if (!role.trim()) {
        alert("Please enter a role");
        return;
    }

    addMessage(
    "⏳ Generating Question...",
    "ai"
);

    const response = await fetch(
    "/start-interview",
        {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
    role: role,
})
        }
    );

    const data = await response.json();

    questionCount = 1;

    currentQuestion = data.question;
    askedQuestions.push(
    data.question
);

    addMessage(
    data.question,
    "ai"
    );


    document.getElementById("answer")
        .value = "";
}

async function submitAnswer() {

    const role =
        document.getElementById("role").value;

    const answer =
        document.getElementById("answer").value;

    addMessage(
        answer,
        "user"
    );

    addMessage(
    "⏳ Evaluating Answer...",
    "feedback"
);

    const response = await fetch(
        "/evaluate-answer",
        {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                role: role,
                question: currentQuestion,
                answer: answer
            })
        }
    );

    const data = await response.json();

    addMessage(
    data.feedback,
    "feedback"
    );

scores.push(data.score);

feedbackHistory.push(
    data.feedback
);

updateScoreboard();
}

async function nextQuestion() {

    const role =
        document.getElementById("role").value;

    if (questionCount >= maxQuestions) {

        addMessage(
    "Interview Complete",
    "ai"
);

        return;
    }

    addMessage(
    "⏳ Generating Question...",
    "ai"
);

    const response = await fetch(
    "/next-question",
        {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                role: role,
                previous_questions: askedQuestions
            })
        }
    );

    const data = await response.json();

    questionCount++;

    currentQuestion = data.question;
    askedQuestions.push(
    data.question
);

    

    addMessage(
    data.question,
    "ai"
);

    

    document.getElementById("answer")
        .value = "";
}
function updateScoreboard() {

    const scoreboard =
        document.getElementById("scoreboard");

    scoreboard.innerHTML = "";

    let total = 0;

    scores.forEach((score, index) => {

        total += score;

        scoreboard.innerHTML += `
            <div class="score-item">
                Question ${index + 1}
                → ${score}/10
            </div>
        `;
    });

    scoreboard.innerHTML += `
        <hr>

        <h3>
            Total Score:
            ${total}/${scores.length * 10}
        </h3>
    `;
}
async function generateReport() {

    const role =
        document.getElementById("role").value;

    document.getElementById("report")
        .innerHTML =
        "⏳ Generating Final Report...";

    const response = await fetch(
        "/final-report",
        {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                role: role,
                feedbacks: feedbackHistory
            })
        }
    );

    const data = await response.json();

    document.getElementById("report")
        .innerText =
        data.report;
}