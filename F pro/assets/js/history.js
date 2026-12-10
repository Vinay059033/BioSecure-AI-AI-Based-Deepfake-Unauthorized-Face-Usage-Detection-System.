async function loadHistory() {

    try {

        const response = await fetch('/history');

        const data = await response.json();

        const historyTable =
            document.getElementById('historyTable');

        historyTable.innerHTML = '';

        data.forEach(item => {

            const row = `
                <tr>
                    <td>${item.filename}</td>
                    <td>${item.verdict}</td>
                    <td>${item.fake_percentage}%</td>
                    <td>${item.frames_analyzed}</td>
                </tr>
            `;

            historyTable.innerHTML += row;
        });

    } catch (error) {

        console.error(error);

        alert('Failed to load history');
    }
}

window.onload = loadHistory;