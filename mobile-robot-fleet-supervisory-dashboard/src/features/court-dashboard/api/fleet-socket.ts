import {
  type FleetSocketListener,
  type FleetSocketStatus,
  FleetSocketStatus as FleetSocketStatusEnum,
} from "@/features/types";

export class FleetWebSocketClient {
  protected readonly url: string;
  protected readonly maxRetries: number;
  protected socket: WebSocket | null = null;
  protected shouldReconnect: boolean;
  protected listeners: FleetSocketListener[] = [];
  protected singleListener: boolean;

  private retries: number;

  constructor(
    url: string,
    maxRetries: number,
    shouldReconnectIfError: boolean = true,
    singleListener: boolean = false
  ) {
    this.maxRetries = maxRetries;
    this.url = url;
    this.retries = 0;
    this.shouldReconnect = shouldReconnectIfError;
    this.singleListener = singleListener;
  }

  private handleAttemptReconnect(): void {
    if (this.shouldReconnect) {
      if (this.retries < this.maxRetries) {
        setTimeout(() => {
          this.retries++;
          this.connect();
        }, 1000 * this.retries);
      } else {
        console.error("Max retries reached, websocket connection failed.");
        this.shouldReconnect = false;
        this.socket = null;
        this.retries = 0;
      }
    }

    this.socket = null;
    this.retries = 0;
  }

  public async connect(): Promise<void> {
    const ws = new WebSocket(this.url);
    console.log(`Connecting to fleet socket on URL ${this.url}...`);

    ws.onopen = () => {
      console.log("Connected to fleet socket sucessfully");
    };

    ws.onerror = (event) => {
      console.error("Error from fleet socket:", event);
      this.handleAttemptReconnect();
    };

    ws.onclose = () => {
      console.log("Disconnected from fleet socket");
    };

    this.socket = ws;
  }

  public async disconnect(): Promise<void> {
    if (this.socket) {
      this.socket.close();
      this.socket = null;
      this.retries = 0;
    }
  }

  private updateSocketMessageListeners(): void {
    if (this.socket) {
      this.socket.onmessage = (event) => {
        try {
          const raw = event.data;
          const parsed = typeof raw === "string" ? JSON.parse(raw) : raw;
          const data = typeof parsed === "string" ? JSON.parse(parsed) : parsed;
          if (
            !data ||
            typeof data !== "object" ||
            typeof data.type !== "string"
          ) {
            return;
          }
          this.listeners.forEach((listener) => listener(data));
        } catch (error) {
          console.error("Invalid fleet socket message:", error);
        }
      };
    }
  }

  private unsubscribe(listener: FleetSocketListener): void {
    this.listeners = this.listeners.filter((l) => l !== listener);

    this.updateSocketMessageListeners();
  }

  public subscribe(listener: FleetSocketListener): () => void {
    if (this.singleListener) {
      this.listeners = [listener];
    } else if (!this.listeners.includes(listener)) {
      this.listeners.push(listener);
    }

    if (this.socket) {
      this.updateSocketMessageListeners();
      return () => this.unsubscribe(listener);
    } else {
      throw new Error("WebSocket is not connected");
    }
  }

  public getStatus(): FleetSocketStatus {
    if (this.socket && this.socket.readyState === WebSocket.OPEN) {
      return FleetSocketStatusEnum.CONNECTED;
    } else if (this.socket && this.socket.readyState === WebSocket.CLOSED) {
      return FleetSocketStatusEnum.DISCONNECTED;
    } else if (this.socket && this.socket.readyState === WebSocket.CONNECTING) {
      return FleetSocketStatusEnum.CONNECTING;
    } else {
      return FleetSocketStatusEnum.ERROR;
    }
  }
}
