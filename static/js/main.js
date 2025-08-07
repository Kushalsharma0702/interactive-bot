document.addEventListener('DOMContentLoaded', () => {
    const recordButton = document.getElementById('recordButton');
    const statusDiv = document.getElementById('status');
    const micIcon = document.getElementById('mic-icon');
    
    // Connect to the Socket.IO server
    const socket = io.connect(location.protocol + '//' + document.domain + ':' + location.port);

    let isRecording = false;
    let mediaRecorder;
    let audioChunks = [];

    // Check for microphone support
    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
        statusDiv.textContent = 'Your browser does not support audio recording.';
        recordButton.disabled = true;
        return;
    }

    recordButton.addEventListener('click', async () => {
        if (isRecording) {
            // Stop recording
            mediaRecorder.stop();
            isRecording = false;
            recordButton.classList.remove('recording');
            statusDiv.textContent = 'Processing... Please wait.';
        } else {
            // Start recording
            try {
                const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
                mediaRecorder = new MediaRecorder(stream);

                mediaRecorder.ondataavailable = event => {
                    audioChunks.push(event.data);
                };

                mediaRecorder.onstop = () => {
                    const audioBlob = new Blob(audioChunks, { type: 'audio/webm' });
                    audioChunks = []; // Clear chunks for next recording
                    
                    // Send the audio blob to the server
                    socket.emit('audio_stream', audioBlob);
                };

                mediaRecorder.start();
                isRecording = true;
                recordButton.classList.add('recording');
                statusDiv.textContent = 'Listening... Speak now.';

            } catch (err) {
                console.error("Error accessing microphone:", err);
                statusDiv.textContent = 'Microphone access denied.';
            }
        }
    });

    // --- Socket Event Handlers ---
    socket.on('connect', () => {
        console.log('Successfully connected to server.');
    });

    socket.on('status_update', (data) => {
        statusDiv.textContent = data.message;
    });

    socket.on('audio_response', (audioBytes) => {
        console.log("Received audio response from server.");
        const audioBlob = new Blob([audioBytes], { type: 'audio/mpeg' });
        const audioUrl = URL.createObjectURL(audioBlob);
        const audio = new Audio(audioUrl);
        
        statusDiv.textContent = 'Playing response...';
        audio.play();

        audio.onended = () => {
            statusDiv.textContent = 'Press the button to start talking';
            URL.revokeObjectURL(audioUrl); // Clean up
        };
    });

    socket.on('error', (data) => {
        console.error("Server Error:", data.message);
        statusDiv.textContent = `Error: ${data.message}`;
    });
});