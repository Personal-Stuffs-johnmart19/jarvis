import { isTauri } from "@/host/core";

let pendingNativeWrite: Promise<void> | null = null;

export async function readTerminalClipboard(): Promise<string | null> {
  if (pendingNativeWrite) {
    try {
      await pendingNativeWrite;
    } catch {
      return null;
    }
  }
  try {
    if (isTauri()) {
      const { readText } = await import("@/host/clipboard");
      return await readText();
    }
    return (await navigator.clipboard?.readText()) ?? "";
  } catch {
    return "";
  }
}

export async function writeTerminalClipboard(text: string): Promise<void> {
  if (isTauri()) {
    const write = async () => {
      const { writeText } = await import("@/host/clipboard");
      await writeText(text);
    };
    const pending = pendingNativeWrite
      ? pendingNativeWrite.catch(() => {}).then(write)
      : write();
    pendingNativeWrite = pending;
    try {
      await pending;
    } finally {
      if (pendingNativeWrite === pending) pendingNativeWrite = null;
    }
    return;
  }
  if (!navigator.clipboard) throw new Error("Clipboard is unavailable");
  await navigator.clipboard.writeText(text);
}
