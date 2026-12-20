document.addEventListener('DOMContentLoaded', function () {
    const form = document.getElementById('submissionForm');
    const submitBtn = document.getElementById('submitBtn');
    const output = document.getElementById('output');

    form.addEventListener('submit', function (e) {
        e.preventDefault();
        submitBtn.disabled = true;
        output.value = '';

        const formData = {
            "youtube-video-url": document.getElementById('youtube-video-url').value,
            "model-name": document.getElementById('model-name').value,
            "temporal-segmentation-option": document.getElementById('temporal-segmentation-option').value
        };

        fetch('/submit', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(formData),
        })
            .then(response => {
                const reader = response.body.getReader();
                const decoder = new TextDecoder();

                function read() {
                    return reader.read().then(({done, value}) => {
                        if (done) {
                            submitBtn.disabled = false;
                            return;
                        }
                        const chunk = decoder.decode(value);
                        const lines = chunk.split('\n');
                        lines.forEach(line => {
                            if (line.startsWith('data: ')) {
                                output.value += line.slice(6) + '\n';
                                output.scrollTop = output.scrollHeight;
                            }
                        });
                        return read();
                    });
                }

                return read();
            })
            .catch(error => {
                console.error('Error:', error);
                output.value += 'An error occurred: ' + error.message + '\n';
                submitBtn.disabled = false;
            });
    });
});