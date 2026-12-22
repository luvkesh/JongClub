// Types for server/rooms.js, so tests in test/ can drive the relay directly.

export interface HubSocket {
  send(text: string): void;
  close(code?: number, reason?: string): void;
  on(event: string, fn: (...args: any[]) => void): void;
}

export interface HubConn {
  peer: string;
  by: string | null;
  guest: boolean;
  rooms: Set<string>;
}

export const PRESENCE_LIMIT: number;
export const MAX_KEYS: number;
/** The label a resume key earns (kept across relay restarts). */
export function labelOfKey(key: string): string;
export const REPORT_REASONS: string[];

export class RoomHub {
  rooms: Map<string, Map<string, unknown>>;
  keys: Map<string, string>;
  conns: Map<string, HubConn>;
  onReport: ((r: Record<string, unknown>) => void) | null;
  attach(ws: HubSocket, ask: { peer?: string | null; key?: string | null }, user: { uid: string; name: string } | null): HubConn;
  onMessage(conn: HubConn, text: string): void;
  occupants(room: string): unknown[];
  closeAll(): void;
}
