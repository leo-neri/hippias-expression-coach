document.addEventListener('DOMContentLoaded', () => {
    // Elementos do modal de desafio
    const challengeModal = document.getElementById('challenge-modal');
    const closeModal = document.getElementById('close-modal');
    const endChallenge = document.getElementById('end-challenge');
    const challengeTimer = document.getElementById('challenge-timer');
    const challengeVideo = document.getElementById('challenge-video');
    
    // Elementos de pontuação
    const smileScore = document.getElementById('smile-score');
    const engagementScore = document.getElementById('engagement-score');
    const clarityScore = document.getElementById('clarity-score');
    const volumeScore = document.getElementById('volume-score');
    
    // Elementos do modal de resultado
    const resultModal = document.getElementById('result-modal');
    const successResult = document.getElementById('success-result');
    const failureResult = document.getElementById('failure-result');
    const failureMessage = document.getElementById('failure-message');
    const closeResult = document.getElementById('close-result');
    const pointsEarned = document.getElementById('points-earned');
    const newLevel = document.getElementById('new-level');
    const newAchievements = document.getElementById('new-achievements');
    const achievementsList = document.getElementById('achievements-list');
    
    let currentChallenge = null;
    let challengeDuration = 0;
    let timerInterval = null;
    let expressionSocket = null;
    let speechSocket = null;
    let mediaRecorder = null;
    let audioContext = null;
    let mediaStream = null;
    
    // Iniciar desafio
    document.querySelectorAll('.start-challenge').forEach(button => {
        button.addEventListener('click', async () => {
            currentChallenge = button.dataset.challengeId;
            challengeDuration = parseInt(button.dataset.duration);
            
            try {
                // Solicitar permissões de mídia
                mediaStream = await navigator.mediaDevices.getUserMedia({
                    video: true,
                    audio: true
                });
                
                // Configurar preview de vídeo
                challengeVideo.srcObject = mediaStream;
                await challengeVideo.play();
                
                // Inicializar WebSockets
                initializeWebSockets();
                
                // Mostrar modal
                challengeModal.classList.remove('hidden');
                challengeModal.classList.add('flex');
                
                // Iniciar timer
                startTimer();
                
            } catch (error) {
                console.error('Erro ao iniciar desafio:', error);
                alert('Não foi possível acessar sua câmera ou microfone. Por favor, verifique as permissões.');
            }
        });
    });
    
    // Inicializar WebSockets
    function initializeWebSockets() {
        // WebSocket para expressões
        expressionSocket = new WebSocket(
            `${window.location.protocol === 'https:' ? 'wss:' : 'ws:'}//${window.location.host}/ws/expressions/`
        );
        
        expressionSocket.onmessage = (event) => {
            const data = JSON.parse(event.data);
            if (data.smile_score !== undefined) {
                smileScore.textContent = data.smile_score.toFixed(2);
            }
            if (data.engagement_score !== undefined) {
                engagementScore.textContent = data.engagement_score.toFixed(2);
            }
        };
        
        // WebSocket para fala
        speechSocket = new WebSocket(
            `${window.location.protocol === 'https:' ? 'wss:' : 'ws:'}//${window.location.host}/ws/speech/`
        );
        
        speechSocket.onmessage = (event) => {
            const data = JSON.parse(event.data);
            if (data.clarity_score !== undefined) {
                clarityScore.textContent = data.clarity_score.toFixed(2);
            }
            if (data.volume_score !== undefined) {
                volumeScore.textContent = data.volume_score.toFixed(2);
            }
        };
        
        // Configurar captura de vídeo
        const canvas = document.createElement('canvas');
        const context = canvas.getContext('2d');
        canvas.width = 640;
        canvas.height = 480;
        
        // Enviar frames de vídeo a cada 100ms
        setInterval(() => {
            if (expressionSocket && expressionSocket.readyState === WebSocket.OPEN) {
                context.drawImage(challengeVideo, 0, 0, canvas.width, canvas.height);
                const frameData = canvas.toDataURL('image/jpeg', 0.8);
                expressionSocket.send(JSON.stringify({
                    type: 'frame',
                    data: frameData
                }));
            }
        }, 100);
        
        // Configurar captura de áudio
        audioContext = new AudioContext();
        const source = audioContext.createMediaStreamSource(mediaStream);
        const processor = audioContext.createScriptProcessor(1024, 1, 1);
        
        processor.onaudioprocess = (e) => {
            if (speechSocket && speechSocket.readyState === WebSocket.OPEN) {
                const audioData = e.inputBuffer.getChannelData(0);
                speechSocket.send(JSON.stringify({
                    type: 'audio',
                    data: Array.from(audioData)
                }));
            }
        };
        
        source.connect(processor);
        processor.connect(audioContext.destination);
    }
    
    // Timer do desafio
    function startTimer() {
        let timeLeft = challengeDuration;
        updateTimer(timeLeft);
        
        timerInterval = setInterval(() => {
            timeLeft--;
            updateTimer(timeLeft);
            
            if (timeLeft <= 0) {
                endChallengeSession();
            }
        }, 1000);
    }
    
    function updateTimer(seconds) {
        const minutes = Math.floor(seconds / 60);
        const remainingSeconds = seconds % 60;
        challengeTimer.textContent = `${minutes.toString().padStart(2, '0')}:${remainingSeconds.toString().padStart(2, '0')}`;
    }
    
    // Encerrar desafio
    function endChallengeSession() {
        clearInterval(timerInterval);
        
        // Coletar métricas finais
        const metrics = {
            smile_score: parseFloat(smileScore.textContent || '0'),
            engagement_score: parseFloat(engagementScore.textContent || '0'),
            clarity_score: parseFloat(clarityScore.textContent || '0'),
            volume_score: parseFloat(volumeScore.textContent || '0')
        };
        
        // Enviar métricas para o servidor
        fetch(`/gameplay/challenges/${currentChallenge}/check/`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': getCookie('csrftoken')
            },
            body: JSON.stringify(metrics)
        })
        .then(response => response.json())
        .then(data => {
            // Fechar modal do desafio
            challengeModal.classList.remove('flex');
            challengeModal.classList.add('hidden');
            
            // Mostrar resultado
            if (data.success) {
                showSuccessResult(data);
            } else {
                showFailureResult(data.message);
            }
        })
        .catch(error => {
            console.error('Erro ao enviar métricas:', error);
            showFailureResult('Ocorreu um erro ao processar o desafio.');
        })
        .finally(() => {
            cleanup();
        });
    }
    
    // Mostrar resultado de sucesso
    function showSuccessResult(data) {
        successResult.classList.remove('hidden');
        failureResult.classList.add('hidden');
        
        pointsEarned.textContent = data.points_earned;
        newLevel.textContent = data.new_level;
        
        if (data.new_achievements && data.new_achievements.length > 0) {
            newAchievements.classList.remove('hidden');
            achievementsList.innerHTML = data.new_achievements.map(achievement => `
                <div class="flex items-center justify-between">
                    <div>
                        <p class="font-semibold">${achievement.name}</p>
                        <p class="text-sm text-gray-600">${achievement.description}</p>
                    </div>
                    <span class="font-bold">+${achievement.points}</span>
                </div>
            `).join('');
        } else {
            newAchievements.classList.add('hidden');
        }
        
        resultModal.classList.remove('hidden');
        resultModal.classList.add('flex');
    }
    
    // Mostrar resultado de falha
    function showFailureResult(message) {
        successResult.classList.add('hidden');
        failureResult.classList.remove('hidden');
        failureMessage.textContent = message;
        
        resultModal.classList.remove('hidden');
        resultModal.classList.add('flex');
    }
    
    // Limpar recursos
    function cleanup() {
        // Parar gravações
        if (mediaRecorder && mediaRecorder.state !== 'inactive') {
            mediaRecorder.stop();
        }
        
        // Fechar conexões de áudio
        if (audioContext && audioContext.state !== 'closed') {
            audioContext.close();
        }
        
        // Parar streams de mídia
        if (mediaStream) {
            mediaStream.getTracks().forEach(track => track.stop());
        }
        
        // Fechar WebSockets
        if (expressionSocket) {
            expressionSocket.close();
        }
        if (speechSocket) {
            speechSocket.close();
        }
        
        // Limpar timer
        clearInterval(timerInterval);
    }
    
    // Event listeners para fechar modais
    closeModal.addEventListener('click', () => {
        cleanup();
        challengeModal.classList.remove('flex');
        challengeModal.classList.add('hidden');
    });
    
    endChallenge.addEventListener('click', endChallengeSession);
    
    closeResult.addEventListener('click', () => {
        resultModal.classList.remove('flex');
        resultModal.classList.add('hidden');
        // Recarregar página para atualizar desafios
        window.location.reload();
    });
    
    // Função auxiliar para obter cookie do CSRF
    function getCookie(name) {
        let cookieValue = null;
        if (document.cookie && document.cookie !== '') {
            const cookies = document.cookie.split(';');
            for (let i = 0; i < cookies.length; i++) {
                const cookie = cookies[i].trim();
                if (cookie.substring(0, name.length + 1) === (name + '=')) {
                    cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                    break;
                }
            }
        }
        return cookieValue;
    }
});
