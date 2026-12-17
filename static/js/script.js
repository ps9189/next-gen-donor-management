function comingSoon(feature) {
    alert(feature + " will be available in the next phase.");
}

async function checkServerStatus() {

    const status = document.getElementById("serverStatus");

    try {

        const response = await fetch("/api/health");

        if (!response.ok) {
            throw new Error("Server unavailable");
        }

        const data = await response.json();

        if (data.status === "online") {

            status.textContent = "● LifeLink server is online";
            status.style.color = "green";

        }

    } catch (error) {

        status.textContent = "● Server is offline";
        status.style.color = "red";

    }
}

checkServerStatus();