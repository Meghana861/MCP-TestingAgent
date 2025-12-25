import { io, Socket } from 'socket.io-client';
import { LogEntry, ExecutionProgress, Agent } from '../types';

class WebSocketService {
  private socket: Socket | null = null;
  private reconnectInterval: number = 5000;
  private maxReconnectAttempts: number = 5;
  private reconnectAttempts: number = 0;

  connect(url: string = 'http://localhost:9000'): Promise<void> {
    console.log('[WebSocket] Attempting to connect to:', url);
    return new Promise((resolve, reject) => {
      try {
        this.socket = io(url, {
          transports: ['polling', 'websocket'],
          upgrade: true,
          forceNew: true,
          timeout: 30000,
          reconnection: true,
          reconnectionDelay: 1000,
          reconnectionAttempts: 5
        });

        this.socket.on('connect', () => {
          console.log('[WebSocket] Connected successfully to:', url);
          this.reconnectAttempts = 0;
          resolve();
        });

        this.socket.on('disconnect', () => {
          console.log('[WebSocket] Disconnected from:', url);
          this.handleReconnect();
        });

        this.socket.on('connect_error', (error) => {
          console.error('[WebSocket] Connection error:', error);
          this.handleReconnect();
        });

        setTimeout(() => {
          if (!this.socket?.connected) {
            console.error('[WebSocket] Connection timeout');
            reject(new Error('Connection timeout'));
          }
        }, 30000);

      } catch (error) {
        console.error('[WebSocket] Failed to create socket:', error);
        reject(error);
      }
    });
  }

  private handleReconnect(): void {
    if (this.reconnectAttempts < this.maxReconnectAttempts) {
      this.reconnectAttempts++;
      console.log(`[WebSocket] Attempting to reconnect (${this.reconnectAttempts}/${this.maxReconnectAttempts})...`);
      setTimeout(() => {
        this.connect();
      }, this.reconnectInterval);
    } else {
      console.error('[WebSocket] Max reconnection attempts reached');
    }
  }

  onLog(callback: (log: LogEntry) => void): void {
    this.socket?.on('log', callback);
  }

  onProgress(callback: (progress: ExecutionProgress) => void): void {
    this.socket?.on('progress', callback);
  }

  onAgentStatus(callback: (agent: Agent) => void): void {
    this.socket?.on('agent_status', callback);
  }

  onTestResult(callback: (testResult: any) => void): void {
    this.socket?.on('test_result', callback);
  }

  onLiveReportUpdate(callback: (reportUpdate: any) => void): void {
    this.socket?.on('live_report_update', callback);
  }

  onExecutionComplete(callback: (result: any) => void): void {
    this.socket?.on('execution_complete', callback);
  }

  emit(event: string, data: any): void {
    if (this.socket?.connected) {
      this.socket.emit(event, data);
    } else {
      console.warn('[WebSocket] Cannot emit - not connected');
    }
  }

  disconnect(): void {
    if (this.socket) {
      console.log('[WebSocket] Disconnecting...');
      this.socket.disconnect();
      this.socket = null;
    }
  }

  get isConnected(): boolean {
    return this.socket?.connected || false;
  }

  removeAllListeners(): void {
    if (this.socket) {
      this.socket.removeAllListeners();
    }
  }
}

export const websocketService = new WebSocketService();
