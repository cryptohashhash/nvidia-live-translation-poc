/**
 * WebRTC Client for NVIDIA Translation POC
 * Handles peer connections between streamers and viewers
 */

class WebRTCClient {
    constructor(role) {
        this.role = role; // 'streamer' or 'viewer'
        this.peerConnection = null;
        this.socket = null;
        this.localStream = null;
        this.remoteStream = null;
        this.isConnected = false;

        // WebRTC configuration with STUN + TURN servers
        // STUN: Discovers public IP addresses
        // TURN: Relays traffic when direct connection fails (NAT traversal)
        this.rtcConfig = {
            iceServers: [
                { urls: 'stun:stun.l.google.com:19302' },
                { urls: 'stun:stun1.l.google.com:19302' },
                {
                    urls: 'turn:openrelay.metered.ca:80',
                    username: 'openrelayproject',
                    credential: 'openrelayproject'
                },
                {
                    urls: 'turn:openrelay.metered.ca:443',
                    username: 'openrelayproject',
                    credential: 'openrelayproject'
                }
            ]
        };

        // Statistics tracking
        this.stats = {
            lastBytesReceived: 0,
            lastBytesSent: 0,
            lastTimestamp: Date.now()
        };
    }

    /**
     * Initialize WebSocket connection to signaling server
     */
    async connect(serverUrl = 'ws://localhost:3000') {
        return new Promise((resolve, reject) => {
            try {
                this.socket = new WebSocket(serverUrl);

                this.socket.onopen = () => {
                    console.log('✅ Connected to signaling server');
                    this.socket.send(JSON.stringify({
                        type: 'join',
                        role: this.role
                    }));
                    this.isConnected = true;
                    resolve();
                };

                this.socket.onmessage = (event) => {
                    this.handleSignalingMessage(JSON.parse(event.data));
                };

                this.socket.onerror = (error) => {
                    console.error('❌ WebSocket error:', error);
                    reject(error);
                };

                this.socket.onclose = () => {
                    console.log('🔌 Disconnected from signaling server');
                    this.isConnected = false;
                };

            } catch (error) {
                reject(error);
            }
        });
    }

    /**
     * Create peer connection
     */
    createPeerConnection() {
        this.peerConnection = new RTCPeerConnection(this.rtcConfig);

        // Handle ICE candidates
        this.peerConnection.onicecandidate = (event) => {
            if (event.candidate) {
                console.log('📤 Sending ICE candidate');
                this.sendSignal({
                    type: 'ice-candidate',
                    candidate: event.candidate
                });
            }
        };

        // Handle connection state changes
        this.peerConnection.onconnectionstatechange = () => {
            console.log('🔄 Connection state:', this.peerConnection.connectionState);

            if (this.peerConnection.connectionState === 'failed') {
                console.error('❌ Peer connection failed');
                this.restartConnection();
            }
        };

        // Handle incoming tracks (for viewers)
        this.peerConnection.ontrack = (event) => {
            console.log('📥 Received remote track:', event.track.kind);
            this.remoteStream = event.streams[0];

            if (this.onRemoteStream) {
                this.onRemoteStream(this.remoteStream);
            }
        };

        return this.peerConnection;
    }

    /**
     * Start local media stream (camera + microphone)
     */
    async startLocalMedia(constraints = null) {
        try {
            const defaultConstraints = {
                video: {
                    width: { ideal: 1280 },
                    height: { ideal: 720 },
                    frameRate: { ideal: 30 }
                },
                audio: {
                    echoCancellation: true,
                    noiseSuppression: true,
                    autoGainControl: true,
                    sampleRate: 16000
                }
            };

            this.localStream = await navigator.mediaDevices.getUserMedia(
                constraints || defaultConstraints
            );

            console.log('✅ Local media started');
            return this.localStream;

        } catch (error) {
            console.error('❌ Failed to access media devices:', error);
            throw error;
        }
    }

    /**
     * Add local stream to peer connection
     */
    addLocalStream() {
        if (!this.localStream) {
            throw new Error('No local stream available');
        }

        if (!this.peerConnection) {
            this.createPeerConnection();
        }

        this.localStream.getTracks().forEach(track => {
            console.log('➕ Adding track to peer connection:', track.kind);
            this.peerConnection.addTrack(track, this.localStream);
        });
    }

    /**
     * Create and send offer (for streamers)
     */
    async createOffer() {
        if (!this.peerConnection) {
            this.createPeerConnection();
        }

        try {
            const offer = await this.peerConnection.createOffer({
                offerToReceiveAudio: true,
                offerToReceiveVideo: true
            });

            await this.peerConnection.setLocalDescription(offer);

            console.log('📤 Sending offer');
            this.sendSignal({
                type: 'offer',
                offer: offer
            });

        } catch (error) {
            console.error('❌ Failed to create offer:', error);
            throw error;
        }
    }

    /**
     * Handle incoming offer (for viewers)
     */
    async handleOffer(offer) {
        if (!this.peerConnection) {
            this.createPeerConnection();
        }

        try {
            await this.peerConnection.setRemoteDescription(new RTCSessionDescription(offer));

            const answer = await this.peerConnection.createAnswer();
            await this.peerConnection.setLocalDescription(answer);

            console.log('📤 Sending answer');
            this.sendSignal({
                type: 'answer',
                answer: answer
            });

        } catch (error) {
            console.error('❌ Failed to handle offer:', error);
            throw error;
        }
    }

    /**
     * Handle incoming answer (for streamers)
     */
    async handleAnswer(answer) {
        try {
            await this.peerConnection.setRemoteDescription(new RTCSessionDescription(answer));
            console.log('✅ Answer set successfully');
        } catch (error) {
            console.error('❌ Failed to handle answer:', error);
            throw error;
        }
    }

    /**
     * Handle incoming ICE candidate
     */
    async handleIceCandidate(candidate) {
        try {
            await this.peerConnection.addIceCandidate(new RTCIceCandidate(candidate));
            console.log('✅ ICE candidate added');
        } catch (error) {
            console.error('❌ Failed to add ICE candidate:', error);
        }
    }

    /**
     * Handle signaling messages
     */
    handleSignalingMessage(message) {
        console.log('📨 Received signaling message:', message.type);

        switch (message.type) {
            case 'offer':
                this.handleOffer(message.offer);
                break;

            case 'answer':
                this.handleAnswer(message.answer);
                break;

            case 'ice-candidate':
                this.handleIceCandidate(message.candidate);
                break;

            case 'viewer-count':
                if (this.onViewerCount) {
                    this.onViewerCount(message.count);
                }
                break;

            case 'metrics':
                if (this.onMetrics) {
                    this.onMetrics(message.data);
                }
                break;

            case 'transcript':
                if (this.onTranscript) {
                    this.onTranscript(message);
                }
                break;

            default:
                console.log('⚠️ Unknown message type:', message.type);
        }
    }

    /**
     * Send signaling message
     */
    sendSignal(message) {
        if (!this.socket || !this.isConnected) {
            console.error('❌ Cannot send signal: not connected');
            return;
        }

        this.socket.send(JSON.stringify(message));
    }

    /**
     * Get connection statistics
     */
    async getStats() {
        if (!this.peerConnection) {
            return null;
        }

        try {
            const stats = await this.peerConnection.getStats();
            const result = {
                audio: { bitrate: 0, packetLoss: 0 },
                video: { bitrate: 0, packetLoss: 0, frameRate: 0 }
            };

            stats.forEach(report => {
                if (report.type === 'inbound-rtp') {
                    const now = Date.now();
                    const bytes = report.bytesReceived;
                    const packets = report.packetsReceived;
                    const packetsLost = report.packetsLost;

                    if (this.stats.lastBytesReceived > 0) {
                        const bitrate = 8 * (bytes - this.stats.lastBytesReceived) /
                                      ((now - this.stats.lastTimestamp) / 1000);

                        const packetLoss = packetsLost / (packets + packetsLost) * 100;

                        if (report.kind === 'audio') {
                            result.audio.bitrate = Math.round(bitrate);
                            result.audio.packetLoss = packetLoss.toFixed(2);
                        } else if (report.kind === 'video') {
                            result.video.bitrate = Math.round(bitrate);
                            result.video.packetLoss = packetLoss.toFixed(2);
                            result.video.frameRate = report.framesPerSecond || 0;
                        }
                    }

                    this.stats.lastBytesReceived = bytes;
                    this.stats.lastTimestamp = now;
                }
            });

            return result;

        } catch (error) {
            console.error('❌ Failed to get stats:', error);
            return null;
        }
    }

    /**
     * Restart connection after failure
     */
    async restartConnection() {
        console.log('🔄 Restarting connection...');

        if (this.peerConnection) {
            this.peerConnection.close();
            this.peerConnection = null;
        }

        if (this.role === 'streamer' && this.localStream) {
            this.createPeerConnection();
            this.addLocalStream();
            await this.createOffer();
        }
    }

    /**
     * Stop all media tracks
     */
    stopLocalMedia() {
        if (this.localStream) {
            this.localStream.getTracks().forEach(track => {
                track.stop();
                console.log('⏹️ Stopped track:', track.kind);
            });
            this.localStream = null;
        }
    }

    /**
     * Close all connections
     */
    disconnect() {
        console.log('🔌 Disconnecting...');

        this.stopLocalMedia();

        if (this.peerConnection) {
            this.peerConnection.close();
            this.peerConnection = null;
        }

        if (this.socket) {
            this.socket.close();
            this.socket = null;
        }

        this.isConnected = false;
        console.log('✅ Disconnected');
    }

    /**
     * Event handlers (to be set by application)
     */
    onRemoteStream = null;  // (stream) => {}
    onViewerCount = null;   // (count) => {}
    onMetrics = null;       // (metrics) => {}
    onTranscript = null;    // (transcript) => {}
}

// Export for use in HTML pages
if (typeof module !== 'undefined' && module.exports) {
    module.exports = WebRTCClient;
}
