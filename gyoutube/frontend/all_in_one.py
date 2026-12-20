HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Transcribe + Summarize YouTube Video</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            line-height: 1.6;
            margin: 0;
            padding: 0;
            background-color: #f4f4f4;
        }
        
        .container {
            width: 80%;
            margin: auto;
            overflow: hidden;
            padding: 20px;
        }
        
        h1 {
            color: #333;
            text-align: center;
        }
        
        form {
            background: #fff;
            padding: 20px;
            margin-bottom: 20px;
            border-radius: 5px;
            box-shadow: 0 0 10px rgba(0, 0, 0, 0.1);
        }
        
        .form-group {
            margin-bottom: 15px;
        }
        
        label {
            display: block;
            margin-bottom: 5px;
        }
        
        input[type="text"] {
            width: 100%;
            padding: 8px;
            border: 1px solid #ddd;
            border-radius: 4px;
        }
        
        button {
            display: block;
            width: 100%;
            padding: 10px;
            background: #333;
            color: #fff;
            border: none;
            border-radius: 4px;
            cursor: pointer;
        }
        
        button:hover {
            background: #555;
        }
        
        button:disabled {
            background: #999;
            cursor: not-allowed;
        }
        
        textarea {
            width: 100%;
            height: 200px;
            padding: 10px;
            margin-top: 20px;
            border: 1px solid #ddd;
            border-radius: 4px;
            resize: vertical;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>Transcribe + Summarize YouTube Video</h1>
        <form id="submissionForm">
            <div class="form-group">
                <label for="youtube-video-url">Youtube Video URL (required):</label>
                <input type="text" id="youtube-video-url" name="youtube video url" required>
            </div>
            <div class="form-group">
                <label for="model-name">Model Name (default to gemma2:9b):</label>
                <input type="text" id="model-name" name="model-name">
            </div>
            <div class="form-group">
                <label for="temporal-segmentation-option">Temporal Segmentation Option (default to 180,6):</label>
                <input type="text" id="temporal-segmentation-option" name="temporal-segmentation-option">
            </div>
            <button type="submit" id="submitBtn">Submit</button>
        </form>
        <textarea id="output" readonly></textarea>
    </div>
    <script>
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
                                const lines = chunk.split('\\n');
                                lines.forEach(line => {
                                    if (line.startsWith('data: ')) {
                                        output.value += line.slice(6) + '\\n';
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
                        output.value += 'An error occurred: ' + error.message + '\\n';
                        submitBtn.disabled = false;
                    });
            });
        });
    </script>
</body>
</html>
"""