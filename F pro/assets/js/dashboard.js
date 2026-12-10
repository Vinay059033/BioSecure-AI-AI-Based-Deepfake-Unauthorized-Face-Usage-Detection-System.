let chartInstance = null;

async function uploadFile() {
    try {
        const fileInput = document.getElementById('file');

        if (!fileInput || fileInput.files.length === 0) {
            alert("Please upload a file");
            return;
        }

        const file = fileInput.files[0];

        // Preview Image/Video
        const previewImage = document.getElementById('previewImage');
        const previewVideo = document.getElementById('previewVideo');

        if (file.type.startsWith('image/')) {
            previewImage.src = URL.createObjectURL(file);
            previewImage.style.display = 'block';

            previewVideo.style.display = 'none';
            previewVideo.src = '';
        } else if (file.type.startsWith('video/')) {
            previewVideo.src = URL.createObjectURL(file);
            previewVideo.style.display = 'block';

            previewImage.style.display = 'none';
            previewImage.src = '';
        }

        const formData = new FormData();
        formData.append('file', file);

        const token = localStorage.getItem('token');

        const response = await fetch('/analyze', {
            method: 'POST',
            headers: {
                Authorization: 'Bearer ' + token
            },
            body: formData
        });

        if (!response.ok) {
            throw new Error(`Server Error: ${response.status}`);
        }

        const data = await response.json();

        if (data.error) {
            alert(data.error);
            return;
        }

        // Update Result
        document.getElementById('result').innerHTML =
            `${data.verdict} (${data.fake_percentage}% Fake)`;

        document.getElementById('frames').innerHTML =
            `Frames Analyzed : ${data.frames_analyzed}`;

        // Update Chart
        const ctx = document.getElementById('chart');

        if (chartInstance) {
            chartInstance.destroy();
        }

        chartInstance = new Chart(ctx, {
            type: 'pie',
            data: {
                labels: ['Fake', 'Real'],
                datasets: [{
                    data: [
                        data.fake_percentage,
                        data.real_percentage
                    ]
                }]
            },
            options: {
                responsive: true
            }
        });

    } catch (error) {
        console.error(error);
        alert("Error: " + error.message);
    }
}