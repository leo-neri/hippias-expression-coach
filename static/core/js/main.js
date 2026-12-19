document.addEventListener('DOMContentLoaded', function() {
    // Elementos da UI
    const videoElement = document.getElementById('videoElement');
    const overlayCanvas = document.getElementById('overlayCanvas');
    const startButton = document.getElementById('startButton');
    const stopButton = document.getElementById('stopButton');
    const smileBar = document.getElementById('smileBar');
    const engagementBar = document.getElementById('engagementBar');
    const attentionStatus = document.getElementById('attentionStatus');
    const tips = document.getElementById('tips');

    let stream = null;
    let expressionWebsocket = null;
    let speechWebsocket = null;
    let animationFrameId = null;
    let audioContext = null;
    let mediaRecorder = null;
    let audioChunks = [];

    // Configuração dos WebSockets
    function setupWebSockets() {
        try {
            const wsScheme = window.location.protocol === 'https:' ? 'wss' : 'ws';
            console.log('Protocolo:', window.location.protocol);
            const host = window.location.host;
            
            console.log('Configurando WebSockets...');
            console.log('Protocol:', wsScheme);
            console.log('Host:', host);
            
            // WebSocket para expressões
            const expressionWsUrl = `${window.location.protocol === 'https:' ? 'wss:' : 'ws:'}//localhost:8001/ws/expressions/`;
            console.log('URL do WebSocket de expressões:', expressionWsUrl);
            
            expressionWebsocket = new WebSocket(expressionWsUrl);
            
            expressionWebsocket.onopen = function(e) {
                console.log('WebSocket de expressões conectado');
                tips.textContent = 'Conexão estabelecida com o servidor de expressões.';
            };
            
            expressionWebsocket.onmessage = function(e) {
                console.log('Mensagem recebida do WebSocket de expressões:', e.data);
                const data = JSON.parse(e.data);
                if (data.type === 'analysis_result') {
                    updateExpressionFeedback(data.data);
                }
            };
            
            expressionWebsocket.onclose = function(e) {
                console.log('WebSocket de expressões desconectado. Código:', e.code, 'Razão:', e.reason);
                tips.textContent = 'Conexão perdida com o servidor de expressões. Tentando reconectar...';
                setTimeout(setupWebSockets, 3000); // Tenta reconectar após 3 segundos
            };
            
            expressionWebsocket.onerror = function(e) {
                console.error('Erro no WebSocket de expressões:', e);
                tips.textContent = 'Erro na conexão com o servidor de expressões.';
            };
            
            // WebSocket para fala
            const speechWsUrl = `${window.location.protocol === 'https:' ? 'wss:' : 'ws:'}//localhost:8001/ws/speech/`;
            console.log('URL do WebSocket de fala:', speechWsUrl);
            
            speechWebsocket = new WebSocket(speechWsUrl);
            
            speechWebsocket.onopen = function(e) {
                console.log('WebSocket de fala conectado');
                tips.textContent = 'Conexão estabelecida com o servidor de fala.';
            };
            
            speechWebsocket.onmessage = function(e) {
                console.log('Mensagem recebida do WebSocket de fala:', e.data);
                const data = JSON.parse(e.data);
                if (data.type === 'analysis_result') {
                    updateSpeechFeedback(data.data);
                }
            };
            
            speechWebsocket.onclose = function(e) {
                console.log('WebSocket de fala desconectado. Código:', e.code, 'Razão:', e.reason);
                tips.textContent = 'Conexão perdida com o servidor de fala. Tentando reconectar...';
                setTimeout(setupWebSockets, 3000); // Tenta reconectar após 3 segundos
            };
            
            speechWebsocket.onerror = function(e) {
                console.error('Erro no WebSocket de fala:', e);
                tips.textContent = 'Erro na conexão com o servidor de fala.';
            };
        } catch (error) {
            console.error('Erro ao configurar WebSockets:', error);
            tips.textContent = 'Erro ao configurar as conexões WebSocket.';
        }
    }

    // Iniciar captura de mídia
    async function startCapture() {
        try {
            stream = await navigator.mediaDevices.getUserMedia({
                video: {
                    width: 640,
                    height: 480,
                    facingMode: 'user'
                },
                audio: true
            });
            
            // Configurar vídeo
            videoElement.srcObject = stream;
            
            // Configurar áudio
            setupAudioProcessing();
            
            // Configurar WebSockets
            setupWebSockets();
            
            // Iniciar análise
            startAnalysis();
            
            startButton.disabled = true;
            stopButton.disabled = false;
        } catch (err) {
            console.error('Erro ao acessar a câmera ou microfone:', err);
            tips.textContent = 'Erro ao acessar a câmera ou microfone. Por favor, verifique as permissões.';
        }
    }

    // Configurar processamento de áudio
    function setupAudioProcessing() {
        audioContext = new AudioContext();
        const source = audioContext.createMediaStreamSource(stream);
        
        // Criar MediaRecorder para capturar áudio
        mediaRecorder = new MediaRecorder(stream);
        
        mediaRecorder.ondataavailable = function(e) {
            audioChunks.push(e.data);
            
            // Quando tivermos dados suficientes, enviar para análise
            if (audioChunks.length > 0) {
                const audioBlob = new Blob(audioChunks);
                const reader = new FileReader();
                
                reader.onloadend = function() {
                    if (speechWebsocket && speechWebsocket.readyState === WebSocket.OPEN) {
                        speechWebsocket.send(JSON.stringify({
                            type: 'audio',
                            data: reader.result
                        }));
                    }
                    audioChunks = [];
                };
                
                reader.readAsDataURL(audioBlob);
            }
        };
        
        // Capturar dados a cada 500ms
        mediaRecorder.start(500);
    }

    // Parar captura de mídia
    function stopCapture() {
        if (stream) {
            stream.getTracks().forEach(track => track.stop());
            stream = null;
        }
        if (expressionWebsocket) {
            expressionWebsocket.close();
            expressionWebsocket = null;
        }
        if (speechWebsocket) {
            speechWebsocket.close();
            speechWebsocket = null;
        }
        if (mediaRecorder) {
            mediaRecorder.stop();
            mediaRecorder = null;
        }
        if (audioContext) {
            audioContext.close();
            audioContext = null;
        }
        if (animationFrameId) {
            cancelAnimationFrame(animationFrameId);
            animationFrameId = null;
        }
        
        videoElement.srcObject = null;
        startButton.disabled = false;
        stopButton.disabled = true;
        
        // Resetar feedback
        resetFeedback();
    }

    // Iniciar análise em tempo real
    function startAnalysis() {
        const canvas = document.createElement('canvas');
        const context = canvas.getContext('2d');
        canvas.width = 640;
        canvas.height = 480;

        function analyze() {
            if (!stream || !expressionWebsocket || expressionWebsocket.readyState !== WebSocket.OPEN) {
                return;
            }

            context.drawImage(videoElement, 0, 0, canvas.width, canvas.height);
            canvas.toBlob(function(blob) {
                const reader = new FileReader();
                reader.onloadend = function() {
                    expressionWebsocket.send(JSON.stringify({
                        type: 'frame',
                        data: reader.result
                    }));
                };
                reader.readAsDataURL(blob);
            }, 'image/jpeg');

            animationFrameId = requestAnimationFrame(analyze);
        }

        analyze();
    }

    // Atualizar feedback de expressões
    function updateExpressionFeedback(results) {
        if (results.error) {
            tips.textContent = 'Nenhum rosto detectado';
            return;
        }

        // Atualizar barras de progresso
        smileBar.style.width = `${results.smile_score * 100}%`;
        engagementBar.style.width = `${results.engagement_score * 100}%`;

        // Atualizar status de atenção
        const eyeContact = results.eye_contact_score > 0.7;
        attentionStatus.innerHTML = eyeContact
            ? '<span class="text-green-500">✓ Bom contato visual</span>'
            : '<span class="text-yellow-500">⚠ Melhorar contato visual</span>';

        // Gerar dicas baseadas nos resultados
        let tipText = '';
        if (results.smile_score < 0.3) {
            tipText += '• Tente sorrir mais naturalmente\n';
        }
        if (results.eye_contact_score < 0.7) {
            tipText += '• Mantenha mais contato visual\n';
        }
        if (results.posture_score < 0.5) {
            tipText += '• Melhore sua postura\n';
        }
        if (results.gesture_score < 0.3) {
            tipText += '• Use mais gestos ao falar\n';
        }

        if (tipText === '') {
            tipText = '✓ Ótimo trabalho! Continue assim!';
        }

        tips.textContent = tipText;
    }

    // Atualizar feedback de fala
    function updateSpeechFeedback(results) {
        if (results.error) {
            return;
        }

        let tipText = tips.textContent + '\n\n';

        if (results.volume_score < 0.5) {
            tipText += '• Fale um pouco mais alto\n';
        } else if (results.volume_score > 0.8) {
            tipText += '• Fale um pouco mais baixo\n';
        }

        if (results.pace_score < 0.5) {
            tipText += '• Ajuste seu ritmo de fala\n';
        }

        if (results.clarity_score < 0.6) {
            tipText += '• Articule melhor as palavras\n';
        }

        if (results.pitch_variation_score < 0.4) {
            tipText += '• Varie mais o tom de voz\n';
        }

        tips.textContent = tipText;
    }

    // Resetar todo o feedback
    function resetFeedback() {
        smileBar.style.width = '0%';
        engagementBar.style.width = '0%';
        attentionStatus.innerHTML = '<span class="text-gray-500">Análise parada</span>';
        tips.textContent = 'Aguardando análise...';
    }

    // Event Listeners
    startButton.addEventListener('click', startCapture);
    stopButton.addEventListener('click', stopCapture);
});
