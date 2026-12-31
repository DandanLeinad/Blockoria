---
icon: lucide/bell
status: Implemented
---

# Spec: Toast Notifications System (v2)

---

## Overview

Robust, accessible, and configurable toast notifications system to replace the current basic implementation.

---

## Functional Requirements

### RF-01: Toast Container with Stack

- **Given** multiple toasts are created in sequence
- **When** rendered
- **Then** they must stack vertically with 8px gap
- **And** maximum 5 toasts visible simultaneously (FIFO: removes the oldest)

### RF-02: Entrance and Exit Animations

- **Entrance**: `slide-in` (translateX 100% → 0, opacity 0 → 1) — 300ms ease-out (already exists)
- **Exit**: `slide-out` (translateX 0 → 100%, opacity 1 → 0) — 200ms ease-in
- **When** auto-dismiss or manual close → exit animation before removing from DOM

### RF-03: Visual Progress Bar

- **Given** toast with defined duration (default 4000ms)
- **When** toast is visible
- **Then** progress bar (top of toast) animates width 100% → 0%
- **And** pauses on hover/focus of the toast

### RF-04: Pause on Hover/Focus

- **Given** toast with auto-dismiss
- **When** user hovers OR focuses (Tab) on the toast
- **Then** countdown pauses
- **When** hover/focus is removed
- **Then** countdown resumes from the paused point

### RF-05: Manual Close

- "X" button at top right corner
- Click → starts exit animation → removes from DOM
- `Escape` key with focus on toast → closes

### RF-06: Action Buttons (Optional)

- **Given** toast with `action: { label: "Undo", onClick: fn }`
- **When** rendered
- **Then** shows secondary button next to close
- Click on action → executes callback → closes toast

### RF-07: Rich Content Support

- **Given** `richContent: <ReactNode>` in options
- **When** rendered
- **Then** renders the node instead of the message string
- **And** message string becomes fallback for screen readers

### RF-08: Persist Option

- **Given** `persist: true` in options
- **When** toast is created
- **Then** does not auto-dismiss (needs manual close or action)
- **And** progress bar does not appear

### RF-09: Configurable Positions

| Position        | CSS                                  |
| --------------- | ------------------------------------ |
| `top-right`     | `top-4 right-4` (default)            |
| `top-left`      | `top-4 left-4`                       |
| `bottom-right`  | `bottom-4 right-4`                   |
| `bottom-left`   | `bottom-4 left-4`                    |
| `top-center`    | `top-4 left-1/2 -translate-x-1/2`    |
| `bottom-center` | `bottom-4 left-1/2 -translate-x-1/2` |

### RF-10: Full Accessibility

- `role="status"` for info/success, `role="alert"` for error
- `aria-live="polite"` (info/success), `aria-live="assertive"` (error)
- `aria-atomic="true"` — screen reader reads complete toast
- Focus management: on open, focuses close button (optional, via prop)
- Keyboard: `Escape` closes, `Tab` navigates between close/action

---

## Proposed API

``` typescript
// ToastContext.tsx — Extended types
export type ToastType = "success" | "error" | "info" | "warning";

export interface ToastAction {
  label: string;
  onClick: () => void;
  variant?: "primary" | "secondary" | "ghost";
}

export interface ToastOptions {
  type?: ToastType;
  duration?: number; // default: 4000ms, 0 = persist
  action?: ToastAction;
  richContent?: ReactNode;
  persist?: boolean; // alias for duration: 0
  position?: ToastPosition; // default: 'top-right'
  onClose?: () => void;
}

export interface Toast {
  id: number;
  message: string;
  type: ToastType;
  options: ToastOptions;
  createdAt: number;
}

export interface ToastContextValue {
  toast: (message: string, options?: ToastOptions) => number; // returns id
  success: (message: string, options?: Omit<ToastOptions, "type">) => number;
  error: (message: string, options?: Omit<ToastOptions, "type">) => number;
  info: (message: string, options?: Omit<ToastOptions, "type">) => number;
  warning: (message: string, options?: Omit<ToastOptions, "type">) => number;
  dismiss: (id: number) => void;
  dismissAll: () => void;
}
```

---

## UI/UX

### Individual Toast

``` mermaid
flowchart TB
    subgraph Toast["Individual Toast"]
        Progress["██████████████████████████████████████████<br/>Progress bar (top)"]
        Content["[Icon]  Toast message here...   [X]"]
        Action["[Action Button]<br/>optional"]
    end

    Toast --> Progress
    Toast --> Content
    Toast --> Action
```

- Border-left colored by type (success=green, error=red, info=blue, warning=amber)
- Background: `bg-card` with `border-border`
- Shadow: `shadow-lg`

### Container Positions

``` mermaid
flowchart LR
    subgraph Top["Top"]
        TL["top-left<br/>┌─────┐<br/>│ ▼ 1 │<br/>│ ▼ 2 │<br/>└─────┘"]
        TC["top-center<br/>┌─────┐<br/>│ ▼ 1 │<br/>│ ▼ 2 │<br/>└─────┘"]
        TR["top-right<br/>┌─────┐<br/>│ ▼ 1 │<br/>│ ▼ 2 │<br/>└─────┘"]
    end

    subgraph Bottom["Bottom"]
        BL["bottom-left<br/>┌─────┐<br/>│ ▲ 1 │<br/>│ ▲ 2 │<br/>└─────┘"]
        BC["bottom-center<br/>┌─────┐<br/>│ ▲ 1 │<br/>│ ▲ 2 │<br/>└─────┘"]
        BR["bottom-right<br/>┌─────┐<br/>│ ▲ 1 │<br/>│ ▲ 2 │<br/>└─────┘"]
    end
```

---

## Acceptance Criteria

1. **Stack**: 5 quick toasts → stack, 6th removes the 1st
2. **Exit animation**: fade+slide 200ms before unmount
3. **Progress bar**: linear animation, pauses on hover, resumes on leave
4. **Hover pause**: countdown stops, resumes on leave
5. **Action button**: executes callback + closes toast
6. **Rich content**: renders custom JSX
7. **Persist**: no progress bar, only closes manually/action
8. **Positions**: 6 positions work via prop on Provider
9. **A11y**: screen reader announces correctly, keyboard navigates
10. **Performance**: zero unnecessary re-renders (memo, useCallback)

---

## Out of Scope

- Toast "promise" (auto-show loading → success/error)
- Toast history (notification center)
- Sounds/audio notifications
- Integration with system notifications (Web Notifications API)
