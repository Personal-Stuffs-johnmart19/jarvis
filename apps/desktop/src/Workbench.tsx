import { useEffect, useRef } from "react";
import { listen } from "@tauri-apps/api/event";
import { t } from "./localization";
import "./workbench.css";
export const workbenchTabs: Record<string, string> = {
  General: "general",
  Themes: "themes",
  Models: "models",
  Integrations: "integrations",
  Agents: "agents",
  Shortcuts: "shortcuts",
  Editor: "editor",
  About: "about",
};
const jarvisSectionAliases: Record<string, string> = {
  ai: "Models",
  connections: "Models",
  speech: "Speech & Voice",
  voice: "Speech & Voice",
  "speech & voice": "Speech & Voice",
  browser: "Browser",
  documents: "Documents",
  rag: "Documents",
  "api usage": "API Usage",
  usage: "API Usage",
  queue: "Queue",
  utilities: "Utilities",
  "network & proxy": "Network & Proxy",
  network: "Network & Proxy",
  camera: "Camera",
  prompts: "Prompts",
  features: "Features",
};
export function resolveSettingsSection(tab: string | undefined): string {
  if (!tab) return "General";
  const direct = Object.keys(workbenchTabs).find(
    (k) => k === tab || workbenchTabs[k] === tab,
  );
  if (direct) return direct;
  const normalized = tab.trim().toLowerCase();
  return jarvisSectionAliases[normalized] || "General";
}
const colorMap: Record<string, string> = {
  foreground: "--text",
  mutedForeground: "--muted",
  card: "--surface",
  border: "--line",
  primary: "--accent",
  input: "--field",
  popover: "--popover",
  popoverForeground: "--popover-foreground",
  background: "--workbench-background",
  secondary: "--button",
};
export function applyWorkbenchTheme(colors: Record<string, string>) {
  for (const [key, variable] of Object.entries(colorMap)) {
    if (typeof colors[key] === "string" && CSS.supports("color", colors[key]))
      document.documentElement.style.setProperty(variable, colors[key]);
    else if (key === "popover" || key === "popoverForeground")
      document.documentElement.style.removeProperty(variable);
  }
}
export function Workbench({
  visible,
  onSettings,
  onMode,
}: {
  visible: boolean;
  onSettings: (value: string) => void;
  onMode: (value: string) => void;
}) {
  const frame = useRef<HTMLIFrameElement>(null);
  const send = () =>
    frame.current?.contentWindow?.postMessage(
      { type: "jarvis:surface", surface: visible ? "files" : "chat" },
      location.origin,
    );
  useEffect(send, [visible]);
  useEffect(() => {
    const receive = (event: MessageEvent) => {
      if (
        event.origin !== location.origin ||
        event.source !== frame.current?.contentWindow
      )
        return;
      if (event.data?.type === "jarvis:surface-ready") send();
      if (event.data?.type === "jarvis:fullscreen")
        window.dispatchEvent(new Event("jarvis-fullscreen"));
      if (event.data?.type === "jarvis:focus-main") {
        onSettings("Chat");
        frame.current?.contentWindow?.postMessage(
          { type: "jarvis:focus-chat" },
          location.origin,
        );
      }

      if (event.data?.type === "jarvis:settings")
        onSettings(resolveSettingsSection(event.data.tab));
      if (event.data?.type === "jarvis:theme" && event.data.colors) {
        applyWorkbenchTheme(event.data.colors);
        if (["dark", "light"].includes(event.data.mode))
          onMode(event.data.mode);
        localStorage.setItem(
          "jarvis.workbench.palette",
          JSON.stringify(event.data.colors),
        );
      }
    };
    const focus = (event: Event) =>
      frame.current?.contentWindow?.postMessage(
        {
          type: "jarvis:focus-chat",
          text: (event as CustomEvent<string>).detail,
        },
        location.origin,
      );
    const theme = (event: Event) =>
      frame.current?.contentWindow?.postMessage(
        {
          type: "jarvis:set-theme",
          mode: (event as CustomEvent<string>).detail,
        },
        location.origin,
      );
    const hints = () =>
      frame.current?.contentWindow?.postMessage(
        { type: "jarvis:suggestions" },
        location.origin,
      );
    window.addEventListener("jarvis-theme-mode", theme);
    window.addEventListener("message", receive);
    window.addEventListener("jarvis-focus-chat", focus);
    window.addEventListener("jarvis-suggestions", hints);
    const off = listen<string>("jarvis:workbench-settings", (e) =>
      onSettings(resolveSettingsSection(e.payload)),
    );
    return () => {
      window.removeEventListener("jarvis-theme-mode", theme);
      window.removeEventListener("message", receive);
      window.removeEventListener("jarvis-focus-chat", focus);
      window.removeEventListener("jarvis-suggestions", hints);
      void off.then((un) => un());
    };
  }, [visible, onSettings, onMode]);
  return (
    <section
      className="workbench-space glass"
      aria-label={t(visible ? "Files & Tools" : "Assistant Chat")}
    >
      <iframe
        ref={frame}
        title={t("Jarvis shared chat and tools")}
        src="workbench.html"
        onLoad={send}
      />
    </section>
  );
}
