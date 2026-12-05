import { jsx as _jsx, jsxs as _jsxs } from "react/jsx-runtime";
import { useEffect, useMemo, useRef, useState } from "react";
import { createRenderedRegion, DEFAULT_AESTHETIC_VALUES, DEFAULT_HOVER_AESTHETIC, getAesForRegion, getIndexedDataForRegion, isAesPayload, resolveIndexedAesthetic, } from "../types";
import { DEFAULT_FOCUS_AESTHETIC, KEY_BINDINGS } from "../a11y";
import { normalizeRegions } from "../utils/regions";
import { assignLayers, resolveGroupAesthetic } from "../utils/layers";
import { renderElement } from "../utils/renderElement";
const DEFAULT_VIEWBOX = "0 0 100 100";
function buildSelected(value) {
    const set = new Set();
    if (!value)
        return set;
    Object.entries(value).forEach(([id, val]) => {
        if (val > 0)
            set.add(id);
    });
    return set;
}
function normalizeFillColor(fillColor, regions) {
    if (!fillColor)
        return undefined;
    if (typeof fillColor === "string") {
        return Object.fromEntries(Object.keys(regions).map((id) => [id, fillColor]));
    }
    return fillColor;
}
export function InputMap(props) {
    var _a, _b, _c, _d, _e, _f, _g, _h, _j, _k, _l;
    const { regions, tooltips, fillColor, className, containerStyle, viewBox = DEFAULT_VIEWBOX, mode: modeConfig, aes, layers, outlineMetadata, value, onChange, resolveAesthetic, regionProps, } = props;
    // Detect v0.3 payload format (has __all or _metadata at top level)
    const isV03Format = isAesPayload(aes);
    const aesPayload = isV03Format ? aes : undefined;
    // Extract from nested aes config (handles both old and v0.3 formats)
    // For v0.3: use __all.base/select/hover
    // For old format: use aes.base/select/hover directly
    const legacyAes = !isV03Format ? aes : undefined;
    const aesBase = isV03Format
        ? ((_b = (_a = aesPayload === null || aesPayload === void 0 ? void 0 : aesPayload.__all) === null || _a === void 0 ? void 0 : _a.base) !== null && _b !== void 0 ? _b : DEFAULT_AESTHETIC_VALUES)
        : ((_c = legacyAes === null || legacyAes === void 0 ? void 0 : legacyAes.base) !== null && _c !== void 0 ? _c : DEFAULT_AESTHETIC_VALUES);
    const aesHover = isV03Format ? (_d = aesPayload === null || aesPayload === void 0 ? void 0 : aesPayload.__all) === null || _d === void 0 ? void 0 : _d.hover : legacyAes === null || legacyAes === void 0 ? void 0 : legacyAes.hover;
    const aesSelect = isV03Format ? (_e = aesPayload === null || aesPayload === void 0 ? void 0 : aesPayload.__all) === null || _e === void 0 ? void 0 : _e.select : legacyAes === null || legacyAes === void 0 ? void 0 : legacyAes.select;
    // For v0.3, group aesthetics are in the payload directly (not under .group)
    const aesGroup = isV03Format
        ? undefined // v0.3 uses getAesForRegion instead
        : legacyAes === null || legacyAes === void 0 ? void 0 : legacyAes.group;
    // Extract from nested layers config
    const underlays = layers === null || layers === void 0 ? void 0 : layers.underlay;
    const overlays = layers === null || layers === void 0 ? void 0 : layers.overlay;
    const annotations = layers === null || layers === void 0 ? void 0 : layers.annotation;
    const hidden = layers === null || layers === void 0 ? void 0 : layers.hidden;
    // Extract from nested mode config (supports both string shorthand and full config)
    const normalizedMode = typeof modeConfig === "string" ? { type: modeConfig } : modeConfig;
    const modeType = (_f = normalizedMode === null || normalizedMode === void 0 ? void 0 : normalizedMode.type) !== null && _f !== void 0 ? _f : "multiple";
    const cycle = normalizedMode === null || normalizedMode === void 0 ? void 0 : normalizedMode.n;
    const maxSelection = normalizedMode === null || normalizedMode === void 0 ? void 0 : normalizedMode.maxSelection;
    // Single(allow_deselect=False): clicking the selected region keeps it selected
    const allowDeselect = (_g = normalizedMode === null || normalizedMode === void 0 ? void 0 : normalizedMode.allowDeselect) !== null && _g !== void 0 ? _g : true;
    const aesIndexed = normalizedMode === null || normalizedMode === void 0 ? void 0 : normalizedMode.aesIndexed;
    // Count(max_count=k): counts above k use the same indexed aesthetic as k
    const maxCount = modeType === "count" ? normalizedMode === null || normalizedMode === void 0 ? void 0 : normalizedMode.maxCount : undefined;
    const indexCount = (count) => maxCount !== undefined ? Math.min(count, maxCount) : count;
    // Normalize regions to Element[] format (handles both v0.x strings and v1.x polymorphic elements)
    const normalizedRegions = useMemo(() => normalizeRegions(regions), [regions]);
    // New layer system: assign regions to layers
    const layerAssignment = useMemo(() => assignLayers(normalizedRegions, underlays, overlays, annotations, hidden, outlineMetadata), [normalizedRegions, underlays, overlays, annotations, hidden, outlineMetadata]);
    const normalizedFillColor = useMemo(() => normalizeFillColor(fillColor, normalizedRegions), [fillColor, normalizedRegions]);
    const [hovered, setHovered] = useState(null);
    // Keyboard focus is tracked separately from hover: the two states are
    // independent and can be visible at the same time (spec AC6).
    const [focusedRegion, setFocusedRegion] = useState(null);
    // Roving tabindex: exactly one region is reachable by Tab; arrow keys move
    // between regions inside the widget. null until the user focuses a region,
    // at which point the effective target below takes over.
    const [tabTarget, setTabTarget] = useState(null);
    // First rendered SVG element per region, for programmatic focus
    const regionRefs = useRef(new Map());
    // Use internal state for counts, initialized from value prop
    const [counts, setCounts] = useState(value !== null && value !== void 0 ? value : {});
    const selected = useMemo(() => buildSelected(counts), [counts]);
    // Keyboard navigation order: base-layer regions in DOM order. Overlay,
    // underlay, hidden and annotation regions are excluded by construction,
    // as are base regions that render no elements.
    const interactiveIds = useMemo(() => Array.from(layerAssignment.base).filter((id) => { var _a; return (_a = normalizedRegions[id]) === null || _a === void 0 ? void 0 : _a.length; }), [layerAssignment.base, normalizedRegions]);
    // The single region with tabIndex=0. Until the user focuses one, Tab lands
    // on the first selected region (radio convention), else the first region.
    const effectiveTabTarget = (_k = (_j = (_h = (tabTarget !== null && interactiveIds.includes(tabTarget) ? tabTarget : null)) !== null && _h !== void 0 ? _h : interactiveIds.find((id) => selected.has(id))) !== null && _j !== void 0 ? _j : interactiveIds[0]) !== null && _k !== void 0 ? _k : null;
    const focusRegion = (id) => {
        var _a;
        setTabTarget(id);
        (_a = regionRefs.current.get(id)) === null || _a === void 0 ? void 0 : _a.focus();
    };
    // Sync internal state when value prop changes (for update_map)
    useEffect(() => {
        if (value !== undefined) {
            setCounts(value);
            // Notify Shiny of the new value
            onChange === null || onChange === void 0 ? void 0 : onChange(value);
        }
    }, [value, onChange]);
    // Compute effective cycle and max selection from mode config
    // For "cycle" mode, n is required from modeConfig
    if (modeType === "cycle" && (cycle === undefined || cycle < 2)) {
        throw new Error("Cycle mode requires n >= 2");
    }
    const effectiveCycle = cycle !== null && cycle !== void 0 ? cycle : (modeType === "single" ? 2 : modeType === "multiple" ? 2 : modeType === "count" ? Infinity : 2);
    const effectiveMax = maxSelection !== null && maxSelection !== void 0 ? maxSelection : (modeType === "single"
        ? 1
        : modeType === "multiple"
            ? Infinity
            : modeType === "count"
                ? Infinity
                : Infinity);
    const handleClick = (id) => {
        var _a;
        const current = (_a = counts[id]) !== null && _a !== void 0 ? _a : 0;
        if (modeType === "single" && !allowDeselect && current > 0) {
            return;
        }
        const nextCount = effectiveCycle && Number.isFinite(effectiveCycle) && effectiveCycle > 0
            ? (current + 1) % effectiveCycle
            : current + 1;
        const activeCount = selected.size;
        const isActivating = current === 0 && nextCount > 0;
        const maxSel = Number.isFinite(effectiveMax) ? effectiveMax : Infinity;
        if (isActivating && activeCount >= maxSel) {
            if (maxSel === 1) {
                // Replace the active region with the newly clicked one.
                const next = Object.fromEntries(Object.keys(normalizedRegions).map((key) => [key, key === id ? nextCount : 0]));
                setCounts(next);
                onChange === null || onChange === void 0 ? void 0 : onChange(next);
            }
            // If maxSelection is >1, block new activation to avoid surprise replacements.
            return;
        }
        const next = { ...counts, [id]: nextCount };
        setCounts(next);
        onChange === null || onChange === void 0 ? void 0 : onChange(next);
    };
    // Step a region's value by delta without going through the click path.
    // Only count and cycle modes expose this (spec R1); count is unbounded
    // upward and floors at 0, cycle wraps modulo n.
    const adjustCount = (id, delta) => {
        var _a;
        const current = (_a = counts[id]) !== null && _a !== void 0 ? _a : 0;
        const next = modeType === "cycle"
            ? (((current + delta) % effectiveCycle) + effectiveCycle) % effectiveCycle
            : Math.max(0, current + delta);
        if (next === current)
            return;
        const updated = { ...counts, [id]: next };
        setCounts(updated);
        onChange === null || onChange === void 0 ? void 0 : onChange(updated);
    };
    const handleKeyDown = (id, event) => {
        const action = KEY_BINDINGS[event.key];
        // Unbound keys must fall through untouched so browser and screen-reader
        // shortcuts keep working.
        if (!action)
            return;
        const index = interactiveIds.indexOf(id);
        if (index === -1)
            return;
        const total = interactiveIds.length;
        switch (action) {
            case "next":
                event.preventDefault();
                focusRegion(interactiveIds[(index + 1) % total]);
                break;
            case "prev":
                event.preventDefault();
                focusRegion(interactiveIds[(index - 1 + total) % total]);
                break;
            case "first":
                event.preventDefault();
                focusRegion(interactiveIds[0]);
                break;
            case "last":
                event.preventDefault();
                focusRegion(interactiveIds[total - 1]);
                break;
            case "activate":
                // Same code path as a mouse click, so every mode behaves identically
                // whether it was reached by pointer or keyboard (spec R1).
                event.preventDefault();
                handleClick(id);
                break;
            case "increment":
            case "decrement":
                // +/- only mean something where a region holds a value. Elsewhere
                // they stay unhandled so the keystroke reaches the browser.
                if (modeType !== "count" && modeType !== "cycle")
                    return;
                event.preventDefault();
                adjustCount(id, action === "increment" ? 1 : -1);
                break;
        }
    };
    // ARIA roles per spec R2. Single selection is a radio group; every other
    // input mode is a plain group, because no native role captures "counter"
    // or "cycling state" semantics.
    const rootRole = modeType === "single" ? "radiogroup" : "group";
    const regionRole = modeType === "single" ? "radio" : modeType === "multiple" ? "checkbox" : "button";
    // Only radio and checkbox carry a checked state. For count and cycle the
    // value goes into the accessible name instead ("Tokyo, 3"), since a button
    // has nothing to be checked about.
    const usesCheckedState = modeType === "single" || modeType === "multiple";
    // The root svg has no accessible name: input_map() has no label to point
    // at (see plan.md D4 / T001). Regions are named individually below.
    // Helper to determine element type for a region from _metadata
    const getElementType = (regionId) => {
        var _a, _b;
        const metadata = aesPayload === null || aesPayload === void 0 ? void 0 : aesPayload._metadata;
        if (metadata) {
            if ((_a = metadata.__line) === null || _a === void 0 ? void 0 : _a.includes(regionId))
                return "line";
            if ((_b = metadata.__text) === null || _b === void 0 ? void 0 : _b.includes(regionId))
                return "text";
        }
        return "shape";
    };
    // Helper to render a non-interactive layer (underlay or overlay)
    const renderNonInteractiveLayer = (regionIds, keyPrefix) => {
        return Array.from(regionIds).flatMap((id) => {
            const elements = normalizedRegions[id];
            if (!elements)
                return [];
            // Build aesthetic chain
            let layerAes = { ...DEFAULT_AESTHETIC_VALUES };
            if (isV03Format && aesPayload) {
                // v0.3 format: use getAesForRegion for proper type-based lookup
                const elementType = getElementType(id);
                const byState = getAesForRegion(id, elementType, aesPayload);
                if (byState === null || byState === void 0 ? void 0 : byState.base) {
                    layerAes = { ...layerAes, ...byState.base };
                }
            }
            else {
                // Legacy format: use aesBase + groupAes
                layerAes = { ...layerAes, ...aesBase };
                const groupAes = resolveGroupAesthetic(id, aesGroup, outlineMetadata);
                if (groupAes) {
                    layerAes = { ...layerAes, ...groupAes };
                }
            }
            // Create RenderedRegion to resolve any RelativeExpr
            const region = createRenderedRegion(id, layerAes);
            return elements.map((element, index) => renderElement({
                element,
                key: `${keyPrefix}-${id}-${index}`,
                fill: region.aesthetic.fillColor,
                fillOpacity: region.aesthetic.fillOpacity,
                stroke: region.aesthetic.strokeColor,
                strokeWidth: region.aesthetic.strokeWidth,
                strokeDasharray: region.aesthetic.strokeDasharray,
                nonScalingStroke: region.aesthetic.nonScalingStroke,
                pointerEvents: "none",
            }));
        });
    };
    // Per-region base/select/hover looks. v0.3 payloads resolve region → group →
    // type (__shape/__line/__text) → __all, the same lookup as the base layer;
    // legacy configs use the global looks plus group overrides.
    const stateAesFor = (id) => {
        if (isV03Format && aesPayload) {
            const byState = getAesForRegion(id, getElementType(id), aesPayload);
            return {
                base: byState === null || byState === void 0 ? void 0 : byState.base,
                select: byState === null || byState === void 0 ? void 0 : byState.select,
                hover: byState && "hover" in byState ? byState.hover : aesHover,
            };
        }
        const groupAes = resolveGroupAesthetic(id, aesGroup, outlineMetadata);
        return { base: { ...aesBase, ...(groupAes !== null && groupAes !== void 0 ? groupAes : {}) }, select: aesSelect, hover: aesHover };
    };
    return (_jsxs("svg", { role: rootRole, className: className, style: { width: "100%", height: "100%", ...containerStyle }, viewBox: viewBox, children: [_jsx("g", { children: renderNonInteractiveLayer(layerAssignment.underlay, "underlay") }), _jsx("g", { children: Array.from(layerAssignment.base).flatMap((id) => {
                    var _a;
                    const elements = normalizedRegions[id];
                    if (!elements)
                        return [];
                    const tooltip = tooltips === null || tooltips === void 0 ? void 0 : tooltips[id];
                    const isHovered = hovered === id;
                    const isSelected = selected.has(id);
                    const count = (_a = counts[id]) !== null && _a !== void 0 ? _a : 0;
                    let baseAes = { ...DEFAULT_AESTHETIC_VALUES };
                    if (isV03Format && aesPayload) {
                        // v0.3 format: use getAesForRegion for proper type-based lookup
                        const elementType = getElementType(id);
                        const byState = getAesForRegion(id, elementType, aesPayload);
                        if (byState === null || byState === void 0 ? void 0 : byState.base) {
                            baseAes = { ...baseAes, ...byState.base };
                        }
                    }
                    else {
                        // Legacy format: use aesBase + groupAes
                        baseAes = { ...baseAes, ...aesBase };
                        const groupAes = resolveGroupAesthetic(id, aesGroup, outlineMetadata);
                        if (groupAes) {
                            baseAes = { ...baseAes, ...groupAes };
                        }
                    }
                    // Apply indexed aesthetic if available (for Cycle/Count modes)
                    const indexedData = getIndexedDataForRegion(aesIndexed, id, outlineMetadata);
                    if (indexedData) {
                        const indexedAes = resolveIndexedAesthetic(indexedData, indexCount(count), cycle);
                        // Merge indexed aesthetic - only override properties that are defined
                        baseAes = {
                            ...baseAes,
                            ...(indexedAes.fillColor !== undefined ? { fillColor: indexedAes.fillColor } : {}),
                            ...(indexedAes.fillOpacity !== undefined
                                ? { fillOpacity: indexedAes.fillOpacity }
                                : {}),
                            ...(indexedAes.strokeColor !== undefined
                                ? { strokeColor: indexedAes.strokeColor }
                                : {}),
                            ...(indexedAes.strokeWidth !== undefined
                                ? { strokeWidth: indexedAes.strokeWidth }
                                : {}),
                            ...(indexedAes.strokeDasharray !== undefined
                                ? { strokeDasharray: indexedAes.strokeDasharray }
                                : {}),
                        };
                    }
                    // Apply fillColor if provided (overrides indexed)
                    if (normalizedFillColor && normalizedFillColor[id]) {
                        baseAes.fillColor = normalizedFillColor[id];
                    }
                    // For base layer: do NOT apply aesSelect or selection styling from resolveAesthetic
                    if (resolveAesthetic) {
                        // Always pass isHovered=false and isSelected=false for base layer
                        const overrides = resolveAesthetic({
                            id,
                            mode: modeType,
                            isHovered: false,
                            isSelected: false,
                            count,
                            baseAesthetic: baseAes,
                        });
                        if (overrides) {
                            baseAes = { ...baseAes, ...overrides };
                        }
                    }
                    // Create RenderedRegion to resolve any RelativeExpr
                    const region = createRenderedRegion(id, baseAes);
                    const extraProps = regionProps === null || regionProps === void 0 ? void 0 : regionProps({
                        id,
                        mode: modeType,
                        isHovered,
                        isSelected,
                        count,
                        baseAesthetic: baseAes,
                    });
                    const handleMouseEnter = () => setHovered(id);
                    const handleMouseLeave = () => setHovered((current) => (current === id ? null : current));
                    // Focusing a region also makes it the roving tab target, so Tab
                    // re-entry returns to wherever the user last was — including after
                    // a mouse click, which focuses the element it hits.
                    const handleFocus = () => {
                        setFocusedRegion(id);
                        setTabTarget(id);
                    };
                    const handleBlur = () => setFocusedRegion((current) => (current === id ? null : current));
                    // Render each element in the region
                    return elements.map((element, index) => {
                        // A region may consist of several elements (e.g. a mainland plus
                        // islands). Only the first carries the keyboard affordances, so
                        // the region is one stop for arrow navigation and one node for
                        // assistive technology.
                        const isFocusTarget = index === 0;
                        // Fall back to the region id when no tooltip is supplied: an
                        // imperfect name beats an unnamed control.
                        const accessibleName = usesCheckedState
                            ? (tooltip !== null && tooltip !== void 0 ? tooltip : id)
                            : `${tooltip !== null && tooltip !== void 0 ? tooltip : id}, ${count}`;
                        return renderElement({
                            element,
                            key: `${id}-${index}`,
                            fill: region.aesthetic.fillColor,
                            fillOpacity: region.aesthetic.fillOpacity,
                            stroke: region.aesthetic.strokeColor,
                            strokeWidth: region.aesthetic.strokeWidth,
                            strokeDasharray: region.aesthetic.strokeDasharray,
                            nonScalingStroke: region.aesthetic.nonScalingStroke,
                            cursor: "pointer",
                            onMouseEnter: handleMouseEnter,
                            onMouseLeave: handleMouseLeave,
                            onFocus: handleFocus,
                            onBlur: handleBlur,
                            onClick: () => handleClick(id),
                            onKeyDown: isFocusTarget ? (event) => handleKeyDown(id, event) : undefined,
                            tabIndex: isFocusTarget ? (id === effectiveTabTarget ? 0 : -1) : undefined,
                            role: isFocusTarget ? regionRole : undefined,
                            ariaChecked: isFocusTarget && usesCheckedState ? isSelected : undefined,
                            ariaLabel: isFocusTarget ? accessibleName : undefined,
                            elementRef: isFocusTarget
                                ? (el) => {
                                    if (el)
                                        regionRefs.current.set(id, el);
                                    else
                                        regionRefs.current.delete(id);
                                }
                                : undefined,
                            tooltip,
                            extraProps: extraProps,
                        });
                    });
                }) }), _jsx("g", { children: renderNonInteractiveLayer(layerAssignment.overlay, "overlay") }), _jsx("g", { children: !aesIndexed &&
                    Array.from(selected).flatMap((id) => {
                        var _a;
                        // Only render selection overlay for regions in base layer
                        if (!layerAssignment.base.has(id))
                            return [];
                        const elements = normalizedRegions[id];
                        if (!elements)
                            return [];
                        const count = (_a = counts[id]) !== null && _a !== void 0 ? _a : 0;
                        const regionAes = stateAesFor(id);
                        if (!regionAes.select)
                            return [];
                        // Build base aesthetic
                        let baseAes = { ...DEFAULT_AESTHETIC_VALUES, ...regionAes.base };
                        if (normalizedFillColor && normalizedFillColor[id]) {
                            baseAes.fillColor = normalizedFillColor[id];
                        }
                        // Apply resolveAesthetic to base (without selection state)
                        if (resolveAesthetic) {
                            const overrides = resolveAesthetic({
                                id,
                                mode: modeType,
                                isHovered: false,
                                isSelected: false,
                                count,
                                baseAesthetic: baseAes,
                            });
                            if (overrides) {
                                baseAes = { ...baseAes, ...overrides };
                            }
                        }
                        // Create base RenderedRegion
                        const baseRegion = createRenderedRegion(id, baseAes);
                        // Build selection aesthetic on top of base
                        const selectAes = { ...regionAes.select };
                        // Create selection RenderedRegion with base as parent
                        const selectRegion = createRenderedRegion(id, selectAes, baseRegion);
                        return elements.map((element, index) => renderElement({
                            element,
                            key: `selection-overlay-${id}-${index}`,
                            fill: selectRegion.aesthetic.fillColor,
                            fillOpacity: selectRegion.aesthetic.fillOpacity,
                            stroke: selectRegion.aesthetic.strokeColor,
                            strokeWidth: selectRegion.aesthetic.strokeWidth,
                            strokeDasharray: selectRegion.aesthetic.strokeDasharray,
                            nonScalingStroke: selectRegion.aesthetic.nonScalingStroke,
                            pointerEvents: "none",
                        }));
                    }) }), _jsx("g", { children: hovered &&
                    layerAssignment.base.has(hovered) &&
                    (() => {
                        var _a, _b, _c;
                        const regionAes = stateAesFor(hovered);
                        if (regionAes.hover === null)
                            return null;
                        // Determine effective hover aesthetic
                        const effectiveHover = (_a = regionAes.hover) !== null && _a !== void 0 ? _a : DEFAULT_HOVER_AESTHETIC;
                        // Build the parent chain for the hovered region
                        // Step 1: Create base RenderedRegion
                        let baseAes = { ...DEFAULT_AESTHETIC_VALUES, ...regionAes.base };
                        // Apply indexed aesthetic if available (for Cycle/Count modes)
                        const count = (_b = counts[hovered]) !== null && _b !== void 0 ? _b : 0;
                        const indexedData = getIndexedDataForRegion(aesIndexed, hovered, outlineMetadata);
                        if (indexedData) {
                            const indexedAes = resolveIndexedAesthetic(indexedData, indexCount(count), cycle);
                            baseAes = {
                                ...baseAes,
                                ...(indexedAes.fillColor !== undefined ? { fillColor: indexedAes.fillColor } : {}),
                                ...(indexedAes.fillOpacity !== undefined
                                    ? { fillOpacity: indexedAes.fillOpacity }
                                    : {}),
                                ...(indexedAes.strokeColor !== undefined
                                    ? { strokeColor: indexedAes.strokeColor }
                                    : {}),
                                ...(indexedAes.strokeWidth !== undefined
                                    ? { strokeWidth: indexedAes.strokeWidth }
                                    : {}),
                                ...(indexedAes.strokeDasharray !== undefined
                                    ? { strokeDasharray: indexedAes.strokeDasharray }
                                    : {}),
                            };
                        }
                        if (normalizedFillColor && normalizedFillColor[hovered]) {
                            baseAes.fillColor = normalizedFillColor[hovered];
                        }
                        // Apply resolveAesthetic to get proper styling (including selection colors)
                        if (resolveAesthetic) {
                            const overrides = resolveAesthetic({
                                id: hovered,
                                mode: modeType,
                                isHovered: false, // We're building the parent, not hover state
                                isSelected: selected.has(hovered),
                                count,
                                baseAesthetic: baseAes,
                            });
                            if (overrides) {
                                baseAes = { ...baseAes, ...overrides };
                            }
                        }
                        const baseRegion = createRenderedRegion(hovered, baseAes);
                        // Step 2: If selected and not using indexed aesthetics, create selection RenderedRegion
                        let parentRegion = baseRegion;
                        if (!aesIndexed && selected.has(hovered) && regionAes.select) {
                            parentRegion = createRenderedRegion(hovered, regionAes.select, baseRegion);
                        }
                        // Step 3: Create hover RenderedRegion with parent chain
                        const hoverRegion = createRenderedRegion(hovered, effectiveHover, parentRegion);
                        // Render using resolved aesthetics
                        return (_c = normalizedRegions[hovered]) === null || _c === void 0 ? void 0 : _c.map((element, index) => {
                            var _a, _b;
                            return renderElement({
                                element,
                                key: `hover-overlay-${hovered}-${index}`,
                                fill: (_a = hoverRegion.aesthetic.fillColor) !== null && _a !== void 0 ? _a : "none",
                                fillOpacity: (_b = hoverRegion.aesthetic.fillOpacity) !== null && _b !== void 0 ? _b : (hoverRegion.aesthetic.fillColor ? 1 : 0),
                                stroke: hoverRegion.aesthetic.strokeColor,
                                strokeWidth: hoverRegion.aesthetic.strokeWidth,
                                strokeDasharray: hoverRegion.aesthetic.strokeDasharray,
                                nonScalingStroke: hoverRegion.aesthetic.nonScalingStroke,
                                pointerEvents: "none",
                            });
                        });
                    })() }), _jsx("g", { children: focusedRegion &&
                    layerAssignment.base.has(focusedRegion) &&
                    ((_l = normalizedRegions[focusedRegion]) === null || _l === void 0 ? void 0 : _l.map((element, index) => renderElement({
                        element,
                        key: `focus-overlay-${focusedRegion}-${index}`,
                        fill: DEFAULT_FOCUS_AESTHETIC.fillColor,
                        stroke: DEFAULT_FOCUS_AESTHETIC.strokeColor,
                        strokeWidth: DEFAULT_FOCUS_AESTHETIC.strokeWidth,
                        strokeDasharray: DEFAULT_FOCUS_AESTHETIC.strokeDasharray,
                        nonScalingStroke: DEFAULT_FOCUS_AESTHETIC.nonScalingStroke,
                        pointerEvents: "none",
                    }))) }), _jsx("g", { children: renderNonInteractiveLayer(layerAssignment.annotation, "annotation") })] }));
}
