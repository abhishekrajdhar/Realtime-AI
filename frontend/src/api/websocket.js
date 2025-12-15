/**
 * Simple WebSocket API Wrapper
 * Handles connection, events, and automatic health checks.
 */

export class WebSocketClient {
    constructor(sessionId, handlers) {
        this.sessionId = sessionId;
        this.handlers = handlers; // { onMessage, onOpen, onClose, onError }
        this.socket = null;
        this.isConnected = false;
        this.shouldReconnect = true;
    }

    connect() {
        const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
        // If running via Vite proxy, localhost:5173 -> localhost:8000
        // Use relative path so logic works in both Dev and Prod
        // In dev, vite config proxies /ws -> localhost:8000/ws
        const host = window.location.host;
        const url = `${protocol}//${host}/ws/session/${this.sessionId}`;

        console.log(`[WS] Connecting to ${url}`);

        this.socket = new WebSocket(url);

        this.socket.onopen = () => {
            console.log("[WS] Connected");
            this.isConnected = true;
            if (this.handlers.onOpen) this.handlers.onOpen();
        };

        this.socket.onclose = () => {
            console.log("[WS] Disconnected");
            this.isConnected = false;
            if (this.handlers.onClose) this.handlers.onClose();
        };

        this.socket.onerror = (err) => {
            console.error("[WS] Error", err);
            if (this.handlers.onError) this.handlers.onError(err);
        };

        this.socket.onmessage = (event) => {
            try {
                const data = JSON.parse(event.data);
                if (this.handlers.onMessage) this.handlers.onMessage(data);
            } catch (e) {
                console.error("[WS] Message Parse Error", e);
            }
        };
    }

    send(type, content) {
        if (!this.socket || this.socket.readyState !== WebSocket.OPEN) {
            console.warn("[WS] Cannot send, socket not open");
            return;
        }
        this.socket.send(JSON.stringify({ type, content }));
    }

    disconnect() {
        this.shouldReconnect = false;
        if (this.socket) {
            this.socket.close();
        }
    }
}
