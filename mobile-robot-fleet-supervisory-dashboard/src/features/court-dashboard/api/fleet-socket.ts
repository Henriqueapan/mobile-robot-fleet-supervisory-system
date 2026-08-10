import {
  type FleetSocketListener,
  type FleetSocketStatus,
  FleetSocketStatus as FleetSocketStatusEnum,
} from "@/features/court-dashboard/types";

type StatusListener = (status: FleetSocketStatus) => void;

export class FleetWebSocketClient {
  protected readonly url: string;
  protected readonly maxRetries: number;
  protected socket: WebSocket | null = null;
  protected shouldReconnect: boolean;
  protected listeners: FleetSocketListener[] = [];
  protected singleListener: boolean;
  protected statusListeners: StatusListener[] = [];

  private retries: number;
  private intentionalClose = false;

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

  private emitStatus(status: FleetSocketStatus): void {
    this.statusListeners.forEach((listener) => listener(status));
  }

  private handleAttemptReconnect(): void {
    if (!this.shouldReconnect || this.intentionalClose) {
      this.socket = null;
      this.emitStatus(FleetSocketStatusEnum.DISCONNECTED);
      return;
    }

    if (this.retries < this.maxRetries) {
      this.retries++;
      this.emitStatus(FleetSocketStatusEnum.CONNECTING);
      setTimeout(() => {
        void this.connect();
      }, 1000 * this.retries);
    } else {
      console.error("Max retries reached, websocket connection failed.");
      this.shouldReconnect = false;
      this.socket = null;
      this.retries = 0;
      this.emitStatus(FleetSocketStatusEnum.ERROR);
    }
  }

  public async connect(): Promise<void> {
    this.intentionalClose = false;
    this.emitStatus(FleetSocketStatusEnum.CONNECTING);

    const ws = new WebSocket(this.url);
    console.log(`Connecting to fleet socket on URL ${this.url}...`);

    ws.onopen = () => {
      console.log("Connected to fleet socket sucessfully");
      this.retries = 0;
      this.emitStatus(FleetSocketStatusEnum.CONNECTED);
    };

    ws.onerror = () => {
      console.error("Error from fleet socket");
      this.emitStatus(FleetSocketStatusEnum.ERROR);
    };

    ws.onclose = () => {
      console.log("Disconnected from fleet socket");
      if (this.intentionalClose) {
        this.socket = null;
        this.emitStatus(FleetSocketStatusEnum.DISCONNECTED);
        return;
      }
      this.handleAttemptReconnect();
    };

    this.socket = ws;
    // TODO: Why is this needed?
    this.updateSocketMessageListeners();
  }

  public async disconnect(): Promise<void> {
    this.intentionalClose = true;
    if (this.socket) {
      this.socket.close();
      this.socket = null;
      this.retries = 0;
    }
    this.emitStatus(FleetSocketStatusEnum.DISCONNECTED);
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

    this.updateSocketMessageListeners();
    return () => this.unsubscribe(listener);
  }

  public subscribeStatus(listener: StatusListener): () => void {
    if (!this.statusListeners.includes(listener)) {
      this.statusListeners.push(listener);
    }
    return () => {
      this.statusListeners = this.statusListeners.filter((l) => l !== listener);
    };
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

  public sendRobotCommand(robot_id: string, command: string): void {
    if (this.socket) {
      this.socket.send(
        JSON.stringify({
          type: "robot_command",
          robot_id,
          command,
        })
      );
    }
  }
}
