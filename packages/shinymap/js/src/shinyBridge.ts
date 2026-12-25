/**
 * Shiny bridge for shinymap.
 *
 * This module provides the glue code between Python Shiny and the React components.
 * It handles:
 * - Waiting for the global bundle to load
 * - Converting snake_case props from Python to camelCase for React
 * - Mounting input/output map components
 * - Handling Shiny custom messages for update_map()
 *
 * Built separately from the main bundle and loaded after shinymap.global.js.
 */

import type { InputMapProps, OutputMapProps, RegionId } from "./types";
import { snakeToCamelDeep } from "./utils/caseConvert";

// Type for the global shinymap API
interface ShinyMapAPI {
  renderInputMap: (
    target: HTMLElement,
    props: InputMapProps,
    onChange?: (value: Record<RegionId, number>) => void
  ) => { unmount: () => void };
  renderOutputMap: (target: HTMLElement, props: OutputMapProps) => { unmount: () => void };
}

// Extend HTMLElement to include our custom properties
interface ShinyMapElement extends HTMLElement {
  __shinymapRoot?: { unmount: () => void };
  // A value update_map() sent that the map has not applied yet (#155)
  __shinymapPendingValue?: Record<RegionId, number>;
  dataset: DOMStringMap & {
    shinymapMounted?: string;
    shinymapInputId?: string;
    shinymapInputMode?: string;
    shinymapProps?: string;
    shinymapPayload?: string;
    shinymapInput?: string;
    shinymapOutput?: string;
    shinymapClickInputId?: string;
  };
}

// Shiny types
interface ShinyInterface {
  setInputValue: (id: string, value: unknown, options?: { priority?: string }) => void;
  addCustomMessageHandler: (type: string, handler: (message: unknown) => void) => void;
}

declare global {
  interface Window {
    shinymap?: ShinyMapAPI;
    Shiny?: ShinyInterface;
    shinymapScan?: (root?: HTMLElement | Document) => void;
    localStorage?: Storage;
  }
  var shinymap: ShinyMapAPI | undefined;
}

/**
 * Report each output_map's page key (#71) as a hidden input.
 *
 * output_map() records its settings on the server under a key derived from them and
 * puts the key in a hidden element of its container; @render_map looks the settings up
 * by it. An input binding (not setInputValue) makes the key part of Shiny's initial
 * input values, so the first render needs no extra round trip. Registered right away,
 * outside bootstrap(), so it exists before Shiny binds the page's inputs.
 */
function registerPageKeyBinding(): void {
  const shiny = (
    window as unknown as {
      Shiny?: {
        InputBinding?: new () => object;
        inputBindings?: { register: (b: object, name: string) => void };
      };
    }
  ).Shiny;
  const $ = (window as unknown as { jQuery?: (x: unknown) => { find: (sel: string) => unknown } })
    .jQuery;
  if (!shiny?.InputBinding || !shiny.inputBindings || !$) return;
  const binding = Object.assign(new shiny.InputBinding(), {
    find: (scope: unknown) => $(scope).find(".shinymap-page-key"),
    getId: (el: HTMLElement) => el.dataset.shinymapKeyInput ?? null,
    getValue: (el: HTMLElement) => el.dataset.shinymapKey ?? null,
    // The server's handler for this type keeps the key out of bookmarks
    getType: () => "shinymap.pageKey",
    subscribe: () => {},
    unsubscribe: () => {},
  });
  shiny.inputBindings.register(binding, "shinymap.pageKey");
}

const RETRY_MS = 50;

registerPageKeyBinding();

function globalApi(): ShinyMapAPI | null {
  return (
    (typeof globalThis !== "undefined" && globalThis.shinymap) ||
    (typeof window !== "undefined" && window.shinymap) ||
    (typeof shinymap !== "undefined" ? shinymap : null) ||
    null
  );
}

/**
 * Draw an output map's payload into the React root on its element.
 *
 * The root is created on the first draw and reused after it, so a new
 * @render_map value (or update_map) repaints only what changed (#245).
 */
function drawOutput(el: ShinyMapElement, rawPayload: Record<string, unknown>): void {
  const api = globalApi();
  if (!api) {
    setTimeout(() => drawOutput(el, rawPayload), RETRY_MS);
    return;
  }
  el.dataset.shinymapPayload = JSON.stringify(rawPayload);
  const payload = snakeToCamelDeep(rawPayload) as OutputMapProps;
  const clickInputId = el.dataset.shinymapClickInputId;
  const onRegionClick =
    clickInputId && window.Shiny && typeof window.Shiny.setInputValue === "function"
      ? (id: RegionId): void => window.Shiny!.setInputValue(clickInputId, id, { priority: "event" })
      : undefined;
  api.renderOutputMap(el, { ...payload, onRegionClick });
}

function unmountOutput(el: ShinyMapElement): void {
  if (el.__shinymapRoot) {
    el.__shinymapRoot.unmount();
    delete el.__shinymapRoot;
  }
  delete el.dataset.shinymapPayload;
}

/**
 * The output binding behind @render_map, which sends {payload, click_input_id}.
 */
function registerOutputBinding(): void {
  const shiny = (
    window as unknown as {
      Shiny?: {
        OutputBinding?: new () => {
          renderError: (el: HTMLElement, err: { message: string }) => void;
        };
        outputBindings?: { register: (b: object, name: string) => void };
      };
    }
  ).Shiny;
  const $ = (window as unknown as { jQuery?: (x: unknown) => { find: (sel: string) => unknown } })
    .jQuery;
  if (!shiny?.OutputBinding || !shiny.outputBindings || !$) return;
  const base = new shiny.OutputBinding();
  const baseRenderError = base.renderError.bind(base);
  const binding = Object.assign(base, {
    find: (scope: unknown) => $(scope).find(".shinymap-output"),
    renderValue: (el: ShinyMapElement, data: unknown): void => {
      if (data === null || data === undefined) {
        unmountOutput(el);
        return;
      }
      const { payload, click_input_id: clickInputId } = data as {
        payload: Record<string, unknown>;
        click_input_id?: string | null;
      };
      if (clickInputId) {
        el.dataset.shinymapClickInputId = clickInputId;
      } else {
        delete el.dataset.shinymapClickInputId;
      }
      drawOutput(el, payload);
    },
    // Shiny writes the error message into the element: the React root goes first
    renderError: (el: ShinyMapElement, err: { message: string }): void => {
      unmountOutput(el);
      baseRenderError(el, err);
    },
  });
  shiny.outputBindings.register(binding, "shinymap.outputMap");
}

registerOutputBinding();

const MAX_WAIT_MS = 5000;

type MapModeType = "single" | "multiple" | "count" | "cycle";

function bootstrap(start = performance.now()): void {
  const api =
    (typeof globalThis !== "undefined" && globalThis.shinymap) ||
    (typeof window !== "undefined" && window.shinymap) ||
    (typeof shinymap !== "undefined" ? shinymap : null);

  if (
    !api ||
    typeof api.renderInputMap !== "function" ||
    typeof api.renderOutputMap !== "function"
  ) {
    const elapsed = performance.now() - start;
    if (elapsed < MAX_WAIT_MS) {
      setTimeout(() => bootstrap(start), RETRY_MS);
    } else {
      console.warn("[shinymap] Global bundle not found after waiting; maps will not render.");
    }
    return;
  }

  const DEBUG = Boolean(window.localStorage?.getItem("shinymapDebug"));
  const log = (...args: unknown[]): void => {
    if (DEBUG) console.log(...args);
  };

  const { renderInputMap } = api;

  function parseJson(el: ShinyMapElement, key: string): Record<string, unknown> | null {
    const camelKey = key;
    const snakeKey = key.replace(/([A-Z])/g, "_$1").toLowerCase();
    const kebabKey = key.replace(/[A-Z]/g, (m) => `-${m.toLowerCase()}`);

    const raw =
      el.dataset[camelKey as keyof typeof el.dataset] ??
      el.dataset[snakeKey as keyof typeof el.dataset] ??
      el.getAttribute(`data-${kebabKey}`) ??
      el.getAttribute(`data_${snakeKey}`);

    if (!raw) return null;

    try {
      return JSON.parse(raw) as Record<string, unknown>;
    } catch (err) {
      console.warn("[shinymap] Failed to parse data attribute", key, err);
      return null;
    }
  }

  function mountInput(el: ShinyMapElement): void {
    log("[shinymap] mountInput", el);
    if (el.dataset.shinymapMounted === "input") {
      return;
    }

    // Parse props and convert snake_case to camelCase
    const rawProps = parseJson(el, "shinymapProps") || {};
    const props = snakeToCamelDeep(rawProps) as InputMapProps;

    const inputId = el.dataset.shinymapInputId || el.id;

    // Extract mode type from nested mode config
    const modeConfig = (props.mode || {}) as { type?: MapModeType };
    const modeType: MapModeType =
      modeConfig.type || (el.dataset.shinymapInputMode as MapModeType) || "multiple";

    // Check if raw mode is enabled (skip value transformation)
    const rawMode = (props as { raw?: boolean }).raw === true;

    // Transform count map to appropriate format based on mode
    const transformValue = (
      countMap: Record<RegionId, number>
    ): string | string[] | Record<RegionId, number> | null => {
      // If raw mode, always return the count map as-is
      if (rawMode) {
        return countMap;
      }
      if (modeType === "count" || modeType === "cycle") {
        return countMap;
      }
      const selected = Object.entries(countMap)
        .filter(([, count]) => count > 0)
        .map(([id]) => id);

      if (modeType === "single") {
        return selected.length > 0 ? selected[0] : null;
      }
      return selected;
    };

    // Once a value has reached Shiny, a pending initial-value retry must not
    // overwrite it with the initial value. A change made before Shiny is ready
    // is not sent, so the retry still has to run (#147).
    let sent = false;

    const onChange = (value: Record<RegionId, number>): void => {
      if (window.Shiny && typeof window.Shiny.setInputValue === "function" && inputId) {
        sent = true;
        const transformed = transformValue(value);
        window.Shiny.setInputValue(inputId, transformed, { priority: "event" });
      }
    };

    renderInputMap(el, props, onChange);

    // Set initial value with aggressive retries
    const initialCountMap = (props.value as Record<RegionId, number>) ?? {};
    const initialValue = transformValue(initialCountMap);
    if (inputId) {
      let attempts = 0;
      const maxAttempts = 50;
      const trySetValue = (): boolean => {
        attempts++;
        if (sent) {
          return true;
        }
        if (window.Shiny && typeof window.Shiny.setInputValue === "function") {
          window.Shiny.setInputValue(inputId, initialValue);
          log("[shinymap] Set initial value for", inputId, initialValue, `(attempt ${attempts})`);
          return true;
        }
        if (attempts < maxAttempts) {
          setTimeout(trySetValue, 50);
        } else {
          console.warn(
            "[shinymap] Failed to set initial value for",
            inputId,
            "after",
            maxAttempts,
            "attempts"
          );
        }
        return false;
      };
      trySetValue();
    }

    el.dataset.shinymapMounted = "input";
  }

  function scan(root: HTMLElement | Document = document): void {
    const inputSelector = "[data-shinymap-input],.shinymap-input";
    const inputs = Array.from(root.querySelectorAll<ShinyMapElement>(inputSelector));

    // Also check if the root element itself matches
    if (root !== document && root instanceof HTMLElement) {
      if (root.matches(inputSelector)) inputs.push(root as ShinyMapElement);
    }

    log("[shinymap] scan found", inputs.length, "inputs");
    inputs.forEach(mountInput);
  }

  const observer = new MutationObserver((mutations) => {
    for (const mutation of mutations) {
      mutation.addedNodes.forEach((node) => {
        if (!(node instanceof HTMLElement)) return;
        scan(node);
      });
    }
  });

  observer.observe(document.documentElement, {
    childList: true,
    subtree: true,
  });

  const rescan = (root?: HTMLElement | Document): void => {
    if (root && root instanceof HTMLElement) {
      scan(root);
    } else {
      scan();
    }
  };

  document.addEventListener("shiny:outputupdated", (event) => {
    log("[shinymap] shiny:outputupdated event for", (event.target as HTMLElement)?.id);
    setTimeout(() => rescan(event.target as HTMLElement), 10);
  });
  document.addEventListener("shiny:idle", () => {
    log("[shinymap] shiny:idle event");
    rescan();
  });
  document.addEventListener("shiny:connected", () => {
    log("[shinymap] shiny:connected event");
    rescan();
  });

  const doInitialScan = (): void => scan();
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", doInitialScan);
  } else {
    doInitialScan();
  }

  // Delayed scans for outputs that render after initial load
  setTimeout(() => scan(), 25);
  setTimeout(() => scan(), 150);
  setTimeout(() => scan(), 300);
  setTimeout(() => scan(), 500);
  setTimeout(() => scan(), 1000);
  setTimeout(() => scan(), 2000);

  window.shinymapScan = scan;

  // Register custom message handler for update_map()
  if (window.Shiny) {
    window.Shiny.addCustomMessageHandler("shinymap-update", (message: unknown) => {
      try {
        const { id, updates: rawUpdates } = message as {
          id: string;
          updates: Record<string, unknown>;
        };

        // Convert updates from snake_case to camelCase
        const updates = snakeToCamelDeep(rawUpdates);

        const el = document.getElementById(id) as ShinyMapElement | null;
        if (!el) {
          console.warn(`[shinymap] update_map: element with id="${id}" not found`);
          return;
        }

        const isInput = el.classList.contains("shinymap-input") || el.dataset.shinymapInput;
        const isOutput = el.classList.contains("shinymap-output") || el.dataset.shinymapOutput;

        if (isInput) {
          // Parse current props and convert
          const currentRaw = parseJson(el, "shinymapProps") || {};
          const currentProps = snakeToCamelDeep(currentRaw);

          // Merge updates
          const newProps = { ...currentProps, ...updates } as InputMapProps;
          el.dataset.shinymapProps = JSON.stringify(newProps);

          // Send value only when the update gives it: the stored props hold the
          // initial (or last given) value, and passing it again would reset the
          // user's current selection (#155). React may batch two renders into one,
          // so a value not yet applied goes with the next render too; the map
          // reports an applied value through onChange, which clears it.
          const given = (updates as Record<string, unknown>).value as
            | Record<RegionId, number>
            | undefined;
          if (given !== undefined) {
            el.__shinymapPendingValue = given;
          }
          const renderProps = { ...newProps };
          if (el.__shinymapPendingValue !== undefined) {
            renderProps.value = el.__shinymapPendingValue;
          } else {
            delete renderProps.value;
          }

          // Re-render
          if (el.__shinymapRoot && window.shinymap?.renderInputMap) {
            const inputId = el.dataset.shinymapInputId || el.id;

            const modeConfig = (newProps.mode || {}) as { type?: MapModeType };
            const modeType: MapModeType =
              modeConfig.type || (el.dataset.shinymapInputMode as MapModeType) || "multiple";

            // Check if raw mode is enabled (skip value transformation)
            const rawMode = (newProps as { raw?: boolean }).raw === true;

            const transformValue = (
              countMap: Record<RegionId, number>
            ): string | string[] | Record<RegionId, number> | null => {
              // If raw mode, always return the count map as-is
              if (rawMode) return countMap;
              if (modeType === "count" || modeType === "cycle") return countMap;
              const selected = Object.entries(countMap)
                .filter(([, count]) => count > 0)
                .map(([id]) => id);
              if (modeType === "single") {
                return selected.length > 0 ? selected[0] : null;
              }
              return selected;
            };

            const onChange = (value: Record<RegionId, number>): void => {
              delete el.__shinymapPendingValue;
              if (window.Shiny && typeof window.Shiny.setInputValue === "function" && inputId) {
                const transformed = transformValue(value);
                window.Shiny.setInputValue(inputId, transformed, {
                  priority: "event",
                });
              }
            };

            window.shinymap.renderInputMap(el, renderProps, onChange);
          } else {
            // Fallback: unmount and remount; the stored props carry the value
            delete el.__shinymapPendingValue;
            if (el.__shinymapRoot) {
              el.__shinymapRoot.unmount();
              delete el.__shinymapRoot;
            }
            delete el.dataset.shinymapMounted;
            mountInput(el);
          }
        } else if (isOutput) {
          // Parse current payload and convert
          const currentRaw = parseJson(el, "shinymapPayload") || {};
          // drawOutput stores and converts the payload itself, so keep it snake_case
          drawOutput(el, { ...currentRaw, ...(rawUpdates as Record<string, unknown>) });
        } else {
          console.warn(`[shinymap] update_map: element id="${id}" is neither input nor output map`);
        }
      } catch (error) {
        console.error("[shinymap] update_map error:", error);
      }
    });
  }
}

bootstrap();
