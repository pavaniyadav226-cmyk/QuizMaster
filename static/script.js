
let selectedCategory = "";
let questions = [];
let currentQuestion = 0;
let answers = {};
let timerInterval = null;
let timeLeft = 15;
let quizStarted = false;
let submitting = false;

const categories = ["python", "general", "technology"];

const pages = [
    "homePage",
    "quizPage",
    "resultsPage",
    "leaderboardPage"
];

// -----------------------------
// PAGE NAVIGATION
// -----------------------------

function showPage(pageId) {
    pages.forEach(id => {
        document.getElementById(id).classList.add("hidden");
    });

    document.getElementById(pageId).classList.remove("hidden");

    window.scrollTo({
        top: 0,
        behavior: "smooth"
    });
}

// -----------------------------
// JOIN CHALLENGE
// -----------------------------

function showRegistration() {
    if (!selectedCategory) {
        document.getElementById("categorySection").scrollIntoView({
            behavior: "smooth",
            block: "center"
        });
        return;
    }

    const registration = document.getElementById("registrationArea");

    registration.classList.add("visible");

    document.getElementById("registrationMessage").textContent =
        "Great choice! Enter your details to begin.";

    registration.scrollIntoView({
        behavior: "smooth",
        block: "center"
    });
}

// -----------------------------
// SELECT CATEGORY
// -----------------------------

document.querySelectorAll(".category-card").forEach((card, index) => {
    card.addEventListener("click", () => {

        selectedCategory = categories[index];

        document.querySelectorAll(".category-card").forEach(item => {
            item.classList.remove("selected");
        });

        card.classList.add("selected");

        showRegistration();
    });
});

// -----------------------------
// REGISTER PARTICIPANT
// -----------------------------

document.getElementById("registrationForm").addEventListener(
    "submit",
    async function(event) {

        event.preventDefault();

        const message = document.getElementById("registrationMessage");

        if (!selectedCategory) {
            message.textContent = "Please select a topic first.";
            return;
        }

        const name = document.getElementById("participantName").value.trim();
        const username = document.getElementById("participantUsername").value.trim();

        if (!name || !username) {
            message.textContent = "Please enter your name and username.";
            return;
        }

        try {
            message.textContent = "Checking your registration...";

            const response = await fetch("/api/register", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    name: name,
                    username: username,
                    category: selectedCategory
                })
            });

            const data = await response.json();

            if (!response.ok) {
                message.textContent =
                    data.message || "Registration failed.";
                return;
            }

            message.textContent = "Registration successful! Loading quiz...";

            await startQuiz();

        } catch (error) {
            console.error("Registration error:", error);
            message.textContent =
                "Unable to connect to the server. Please try again.";
        }
    }
);

// -----------------------------
// START QUIZ
// -----------------------------

async function startQuiz() {
    try {
        const response = await fetch(
            `/api/quiz/${selectedCategory}`
        );

        const data = await response.json();

        if (!response.ok) {
            alert(data.message || "Unable to load quiz.");
            return;
        }

        if (!data.questions || data.questions.length === 0) {
            alert("No questions available.");
            return;
        }

        questions = data.questions;
        currentQuestion = 0;
        answers = {};

        quizStarted = true;
        submitting = false;

        document.getElementById("quizCategory").textContent =
            selectedCategory.toUpperCase();

        showPage("quizPage");
        showQuestion();

    } catch (error) {
        console.error("Quiz loading error:", error);
        alert("Could not load the quiz. Please try again.");
    }
}

// -----------------------------
// DISPLAY QUESTION
// -----------------------------

function showQuestion() {
    if (!questions.length || !quizStarted) return;

    const question = questions[currentQuestion];

    // Use the actual question ID
    const questionId = String(question.id);

    document.getElementById("questionCount").textContent =
        `Question ${currentQuestion + 1} of ${questions.length}`;

    document.getElementById("questionText").textContent =
        question.question;

    const progress =
        ((currentQuestion + 1) / questions.length) * 100;

    document.getElementById("progressBar").style.width =
        `${progress}%`;

    const optionsContainer =
        document.getElementById("optionsContainer");

    optionsContainer.innerHTML = "";

    question.options.forEach((option, index) => {

        const button = document.createElement("button");

        button.type = "button";
        button.className = "option-btn";
        button.textContent = option;

        // Restore selected answer
        if (answers[questionId] === index) {
            button.classList.add("selected");
        }

        button.addEventListener("click", () => {
            selectAnswer(index);
        });

        optionsContainer.appendChild(button);
    });

    const nextButton = document.getElementById("nextButton");

    nextButton.disabled = answers[questionId] === undefined;

    nextButton.textContent =
        currentQuestion === questions.length - 1
            ? "Finish Quiz →"
            : "Next question →";

    startTimer();
}

// -----------------------------
// SELECT ANSWER
// -----------------------------

function selectAnswer(index) {
    if (!quizStarted || submitting) return;

    const questionId = String(questions[currentQuestion].id);

    // Store answer using question ID
    answers[questionId] = index;

    document.querySelectorAll(".option-btn").forEach((button, i) => {
        button.classList.toggle("selected", i === index);
    });

    document.getElementById("nextButton").disabled = false;
}

// -----------------------------
// TIMER
// -----------------------------

function startTimer() {
    clearInterval(timerInterval);

    timeLeft = 15;

    const timerDisplay = document.getElementById("timer");

    timerDisplay.textContent = timeLeft + " seconds";

    timerInterval = setInterval(() => {

        timeLeft--;

        timerDisplay.textContent = timeLeft + " seconds";

        if (timeLeft <= 0) {
            clearInterval(timerInterval);
            moveNext();
        }

    }, 1000);
}

// -----------------------------
// NEXT QUESTION
// -----------------------------

function moveNext() {
    if (!quizStarted || submitting) return;

    clearInterval(timerInterval);

    if (currentQuestion < questions.length - 1) {

        currentQuestion++;

        showQuestion();

    } else {

        finishQuiz();

    }
}

// -----------------------------
// FINISH QUIZ
// -----------------------------

async function finishQuiz() {
    if (submitting || !quizStarted) return;

    submitting = true;
    quizStarted = false;

    clearInterval(timerInterval);

    const nextButton = document.getElementById("nextButton");

    nextButton.disabled = true;
    nextButton.textContent = "Submitting...";

    try {

        const response = await fetch("/api/submit", {
            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            // IMPORTANT: Send category AND answers
            body: JSON.stringify({
                category: selectedCategory,
                answers: answers
            })
        });

        const data = await response.json();

        if (!response.ok) {

            alert(data.message || "Unable to submit your quiz.");

            submitting = false;
            quizStarted = true;

            nextButton.disabled = false;
            nextButton.textContent = "Finish Quiz →";

            return;
        }

        // Display score
        document.getElementById("finalScore").textContent =
            `${data.score} / ${data.total}`;

        document.getElementById("resultName").textContent =
            data.name || "Participant";

        document.getElementById("percentageText").textContent =
            `${data.percentage}%`;

        if (data.percentage >= 80) {

            document.getElementById("resultMessage").textContent =
                "Excellent work! You did amazing!";

        } else if (data.percentage >= 50) {

            document.getElementById("resultMessage").textContent =
                "Good effort! Keep learning and improving.";

        } else {

            document.getElementById("resultMessage").textContent =
                "Every attempt is a chance to learn. Keep going!";

        }

        // Show results
        showPage("resultsPage");

    } catch (error) {

        console.error("Submission error:", error);

        alert("Something went wrong while submitting your quiz.");

        submitting = false;
        quizStarted = true;

        nextButton.disabled = false;
        nextButton.textContent = "Finish Quiz →";
    }
}

// -----------------------------
// LEADERBOARD
// -----------------------------

async function showLeaderboard() {
    clearInterval(timerInterval);

    try {

        const response = await fetch("/api/leaderboard");

        const data = await response.json();

        if (!response.ok) {
            alert(data.message || "Unable to load leaderboard.");
            return;
        }

        const container =
            document.getElementById("leaderboardContent");

        container.innerHTML = "";

        if (!data.leaderboard || data.leaderboard.length === 0) {

            container.textContent =
                "No participants yet. Be the first to play!";

        } else {

            const table = document.createElement("table");

            table.innerHTML = `
                <thead>
                    <tr>
                        <th>Rank</th>
                        <th>Participant</th>
                        <th>Score</th>
                        <th>Percentage</th>
                    </tr>
                </thead>
                <tbody></tbody>
            `;

            const tbody = table.querySelector("tbody");

            data.leaderboard.forEach((participant, index) => {

                const row = document.createElement("tr");

                const rank = document.createElement("td");
                rank.textContent = `#${participant.rank || index + 1}`;

                const name = document.createElement("td");
                name.textContent = participant.name;

                const score = document.createElement("td");
                score.textContent =
                    `${participant.score} / ${participant.total}`;

                const percentage = document.createElement("td");
                percentage.textContent =
                    `${participant.percentage}%`;

                row.append(rank, name, score, percentage);

                tbody.appendChild(row);
            });

            container.appendChild(table);
        }

        showPage("leaderboardPage");

    } catch (error) {

        console.error("Leaderboard error:", error);

        alert("Unable to connect to the server.");
    }
}

// -----------------------------
// RETURN HOME
// -----------------------------

function goHome() {
    clearInterval(timerInterval);
    showPage("homePage");
}
