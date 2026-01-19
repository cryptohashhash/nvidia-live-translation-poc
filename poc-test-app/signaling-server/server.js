/**
 * WebSocket Signaling Server for NVIDIA Translation POC
 * Handles WebRTC signaling between streamers and viewers
 */

const WebSocket = require('ws');
const http = require('http');
const express = require('express');
const path = require('path');

const app = express();
const server = http.createServer(app);
const wss = new WebSocket.Server({ server });

// Serve frontend files
app.use(express.static(path.join(__dirname, '../frontend')));

// Store connected clients
const clients = {
    streamers: new Map(), // streamerId -> WebSocket
    viewers: new Map()    // viewerId -> WebSocket
};

// Client counter
let clientIdCounter = 0;

/**
 * Handle new WebSocket connection
 */
wss.on('connection', (ws) => {
    const clientId = ++clientIdCounter;
    let role = null;
    let isAuthenticated = false;

    console.log(`✅ New connection: client-${clientId}`);

    ws.on('message', (message) => {
        try {
            const data = JSON.parse(message);
            handleMessage(ws, clientId, data);
        } catch (error) {
            console.error('❌ Failed to parse message:', error);
            ws.send(JSON.stringify({
                type: 'error',
                message: 'Invalid message format'
            }));
        }
    });

    ws.on('close', () => {
        console.log(`🔌 Client disconnected: client-${clientId} (${role})`);

        if (role === 'streamer') {
            clients.streamers.delete(clientId);
            // Notify viewers that stream ended
            broadcastToViewers({
                type: 'stream-ended',
                streamerId: clientId
            });
        } else if (role === 'viewer') {
            clients.viewers.delete(clientId);
        }

        broadcastViewerCount();
    });

    ws.on('error', (error) => {
        console.error(`❌ WebSocket error for client-${clientId}:`, error);
    });

    /**
     * Handle incoming messages
     */
    function handleMessage(ws, clientId, data) {
        console.log(`📨 Message from client-${clientId}:`, data.type);

        switch (data.type) {
            case 'join':
                handleJoin(ws, clientId, data);
                break;

            case 'offer':
                handleOffer(ws, clientId, data);
                break;

            case 'answer':
                handleAnswer(ws, clientId, data);
                break;

            case 'ice-candidate':
                handleIceCandidate(ws, clientId, data);
                break;

            case 'metrics':
                handleMetrics(ws, clientId, data);
                break;

            case 'transcript':
                handleTranscript(ws, clientId, data);
                break;

            case 'request-speak':
                handleRequestSpeak(ws, clientId, data);
                break;

            case 'stop-speak':
                handleStopSpeak(ws, clientId, data);
                break;

            default:
                console.warn(`⚠️ Unknown message type: ${data.type}`);
        }
    }

    /**
     * Handle join request
     */
    function handleJoin(ws, clientId, data) {
        role = data.role;

        if (role === 'streamer') {
            // Check if there's already a streamer (limit to 1 for POC)
            if (clients.streamers.size >= 1) {
                ws.send(JSON.stringify({
                    type: 'error',
                    message: 'A streamer is already active. POC supports only 1 streamer.'
                }));
                ws.close();
                return;
            }

            clients.streamers.set(clientId, ws);
            console.log(`🎙️ Streamer joined: client-${clientId}`);

            ws.send(JSON.stringify({
                type: 'joined',
                role: 'streamer',
                clientId: clientId
            }));

        } else if (role === 'viewer') {
            // Check viewer limit (max 3 for POC)
            if (clients.viewers.size >= 3) {
                ws.send(JSON.stringify({
                    type: 'error',
                    message: 'Maximum viewers reached (3). POC limit.'
                }));
                ws.close();
                return;
            }

            clients.viewers.set(clientId, ws);
            console.log(`👁️ Viewer joined: client-${clientId}`);

            ws.send(JSON.stringify({
                type: 'joined',
                role: 'viewer',
                clientId: clientId
            }));

            // If there's an active streamer, request offer
            if (clients.streamers.size > 0) {
                const streamerId = Array.from(clients.streamers.keys())[0];
                const streamerWs = clients.streamers.get(streamerId);

                console.log(`📤 Sending new-viewer notification to streamer-${streamerId} for viewer-${clientId}`);
                streamerWs.send(JSON.stringify({
                    type: 'new-viewer',
                    viewerId: clientId
                }));
            }

        } else {
            ws.send(JSON.stringify({
                type: 'error',
                message: 'Invalid role. Must be "streamer" or "viewer".'
            }));
            ws.close();
            return;
        }

        isAuthenticated = true;
        broadcastViewerCount();
    }

    /**
     * Handle WebRTC offer
     */
    function handleOffer(ws, clientId, data) {
        if (!isAuthenticated) return;

        // Forward offer to specific viewer
        const viewerId = data.viewerId;
        console.log(`📤 Forwarding offer from streamer-${clientId} to viewer-${viewerId}`);

        const viewerWs = clients.viewers.get(viewerId);
        if (viewerWs) {
            viewerWs.send(JSON.stringify({
                type: 'offer',
                offer: data.offer,
                streamerId: clientId
            }));
        }
    }

    /**
     * Handle WebRTC answer
     */
    function handleAnswer(ws, clientId, data) {
        if (!isAuthenticated) return;

        // Forward answer to streamer
        console.log(`📤 Forwarding answer from viewer-${clientId} to streamer`);

        if (clients.streamers.size > 0) {
            const streamerId = Array.from(clients.streamers.keys())[0];
            const streamerWs = clients.streamers.get(streamerId);

            streamerWs.send(JSON.stringify({
                type: 'answer',
                answer: data.answer,
                viewerId: clientId
            }));
        }
    }

    /**
     * Handle ICE candidate
     */
    function handleIceCandidate(ws, clientId, data) {
        if (!isAuthenticated) return;

        console.log(`📤 Forwarding ICE candidate from client-${clientId}`);

        // Forward to appropriate peer
        if (role === 'streamer') {
            // Forward to specific viewer
            const viewerId = data.viewerId;
            const viewerWs = clients.viewers.get(viewerId);
            if (viewerWs) {
                viewerWs.send(JSON.stringify({
                    type: 'ice-candidate',
                    candidate: data.candidate,
                    streamerId: clientId
                }));
            }
        } else if (role === 'viewer') {
            // Forward to streamer
            if (clients.streamers.size > 0) {
                const streamerId = Array.from(clients.streamers.keys())[0];
                const streamerWs = clients.streamers.get(streamerId);

                streamerWs.send(JSON.stringify({
                    type: 'ice-candidate',
                    candidate: data.candidate,
                    viewerId: clientId
                }));
            }
        }
    }

    /**
     * Handle metrics update
     */
    function handleMetrics(ws, clientId, data) {
        if (!isAuthenticated) return;

        // Broadcast metrics to all clients
        broadcastToAll({
            type: 'metrics',
            data: data.data,
            streamerId: clientId
        });
    }

    /**
     * Handle transcript update
     */
    function handleTranscript(ws, clientId, data) {
        if (!isAuthenticated) return;

        // Broadcast transcript to all clients
        broadcastToAll({
            type: 'transcript',
            russian: data.russian,
            mandarin: data.mandarin,
            streamerId: clientId
        });
    }

    /**
     * Handle viewer request to speak
     */
    function handleRequestSpeak(ws, clientId, data) {
        if (role !== 'viewer') return;

        // Notify streamer
        if (clients.streamers.size > 0) {
            const streamerId = Array.from(clients.streamers.keys())[0];
            const streamerWs = clients.streamers.get(streamerId);

            streamerWs.send(JSON.stringify({
                type: 'viewer-request-speak',
                viewerId: clientId
            }));
        }
    }

    /**
     * Handle viewer stop speaking
     */
    function handleStopSpeak(ws, clientId, data) {
        if (role !== 'viewer') return;

        // Notify streamer
        if (clients.streamers.size > 0) {
            const streamerId = Array.from(clients.streamers.keys())[0];
            const streamerWs = clients.streamers.get(streamerId);

            streamerWs.send(JSON.stringify({
                type: 'viewer-stop-speak',
                viewerId: clientId
            }));
        }
    }
});

/**
 * Broadcast viewer count to all clients
 */
function broadcastViewerCount() {
    const count = clients.viewers.size;

    broadcastToAll({
        type: 'viewer-count',
        count: count
    });

    console.log(`👥 Viewer count: ${count}`);
}

/**
 * Broadcast message to all clients
 */
function broadcastToAll(message) {
    const data = JSON.stringify(message);

    clients.streamers.forEach((ws) => {
        if (ws.readyState === WebSocket.OPEN) {
            ws.send(data);
        }
    });

    clients.viewers.forEach((ws) => {
        if (ws.readyState === WebSocket.OPEN) {
            ws.send(data);
        }
    });
}

/**
 * Broadcast message to all viewers
 */
function broadcastToViewers(message) {
    const data = JSON.stringify(message);

    clients.viewers.forEach((ws) => {
        if (ws.readyState === WebSocket.OPEN) {
            ws.send(data);
        }
    });
}

/**
 * Broadcast message to all streamers
 */
function broadcastToStreamers(message) {
    const data = JSON.stringify(message);

    clients.streamers.forEach((ws) => {
        if (ws.readyState === WebSocket.OPEN) {
            ws.send(data);
        }
    });
}

// Start server
const PORT = process.env.PORT || 3000;

server.listen(PORT, '0.0.0.0', () => {
    console.log('');
    console.log('╔════════════════════════════════════════════════════════╗');
    console.log('║   NVIDIA Translation POC - Signaling Server           ║');
    console.log('╚════════════════════════════════════════════════════════╝');
    console.log('');
    console.log(`✅ Server running on http://localhost:${PORT}`);
    console.log('');
    console.log('📊 Status:');
    console.log(`   - Streamers: 0 / 1`);
    console.log(`   - Viewers: 0 / 3`);
    console.log('');
    console.log('💰 Cost: $1.11/hour (VM + GPU)');
    console.log('');
    console.log('Press Ctrl+C to stop');
    console.log('');
});

// Graceful shutdown
process.on('SIGTERM', () => {
    console.log('🔌 Shutting down server...');
    server.close(() => {
        console.log('✅ Server stopped');
        process.exit(0);
    });
});

process.on('SIGINT', () => {
    console.log('');
    console.log('🔌 Shutting down server...');
    server.close(() => {
        console.log('✅ Server stopped');
        process.exit(0);
    });
});
