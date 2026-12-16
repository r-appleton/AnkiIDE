/// <reference lib="dom" />
/// <reference lib="dom.iterable" />

/**
 * Sends a command string from the Anki reviewer webview to Python.
 */
declare function pycmd(cmd: string): void;

/**
 * Common global helper for persistence variables used across Anki card templates.
 */
declare var Persistence: {
    isAvailable(): boolean;
    setItem(key: string, value: any): void;
    getItem(key: string): any;
    removeItem(key: string): void;
    clear(): void;
};
