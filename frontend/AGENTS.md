# Frontend

Next.js 16 (App Router, React 19) single-board Kanban UI, built as a static export
(`output: 'export'` -> `out/`) and served by the FastAPI backend. Access is gated behind a
session-cookie login. The board itself is still in-memory and resets on reload; backend
persistence and AI arrive in later plan steps.

## Stack

- Next.js 16 + React 19, TypeScript
- Tailwind CSS v4 (via `@tailwindcss/postcss`), design tokens in `src/app/globals.css`
- `@dnd-kit/core` + `@dnd-kit/sortable` for drag and drop
- `clsx` for conditional class names
- Vitest + Testing Library for unit/component tests, Playwright for e2e

## Layout

- `src/app/layout.tsx` - root layout, loads Space Grotesk (display) and Manrope (body) fonts
- `src/app/page.tsx` - renders `<App />` at `/`
- `src/app/globals.css` - Tailwind import and CSS variables for the brand color scheme
- `src/lib/kanban.ts` - data model and pure board logic (see below)
- `src/lib/api.ts` - same-origin API client (`getMe`, `login`, `logout`, `getBoard`,
  `saveBoard`, `sendChat`)
- `src/components/` - UI components
- `src/test/setup.ts`, `src/test/vitest.d.ts` - Vitest setup and type shims
- `tests/` - Playwright e2e specs (`auth.spec.ts`, `kanban.spec.ts`, `ai.spec.ts`) +
  `helpers.ts`. Run serially (`workers: 1`); `ai.spec.ts` makes a real OpenRouter call

## Data model (`src/lib/kanban.ts`)

- `Card` = `{ id, title, details }`
- `Column` = `{ id, title, cardIds: string[] }`
- `BoardData` = `{ columns: Column[], cards: Record<string, Card> }` - cards are normalized
  into a lookup, column order is `cardIds`
- `initialData` - seed board (5 columns, 8 cards) used as the demo's initial state
- `moveCard(columns, activeId, overId)` - pure function returning next columns for a drag,
  handles same-column reorder and cross-column moves; `overId` may be a card or a column id
- `createId(prefix)` - generates a `prefix-<random><time>` id

This `BoardData` shape is the natural contract for the backend JSON blob (see docs/PLAN.md).

## Components (`src/components/`)

- `App.tsx` - `"use client"` auth gate. On mount calls `getMe`; renders `LoginForm` when
  signed out, `KanbanBoard` (with `onLogout`) when signed in.
- `LoginForm.tsx` - username/password form; posts via `login`, shows an error on 401.
- `ChatSidebar.tsx` - `"use client"` AI chat panel rendered beside the board. Keeps the
  conversation, posts via `sendChat`, and calls `onBoardChange` to refresh the board when
  the assistant returns `board_updated`. Has pending ("Thinking...") and error states.
- `KanbanBoard.tsx` - `"use client"` root. Loads the board via `getBoard` on mount
  (loading/error states), wires `DndContext` (PointerSensor, `closestCorners`), and owns
  handlers: `handleDragStart/End`, `handleRenameColumn`, `handleAddCard`, `handleDeleteCard`.
  Every mutation goes through `persist()`: optimistic local update + `saveBoard` PUT (shows
  a save-error banner on failure). Renders header + 5-column grid and a `DragOverlay`.
- `KanbanColumn.tsx` - droppable column; renders an editable title input (rename on change),
  a `SortableContext` of cards, an empty-state placeholder, and `NewCardForm`.
- `KanbanCard.tsx` - sortable/draggable card with a Remove button.
- `KanbanCardPreview.tsx` - non-interactive card used inside the drag overlay.
- `NewCardForm.tsx` - collapsible add-card form (title required, details optional).

Board state loads from and persists to the backend (`/api/board`) through `persist()`. The
AI chat sidebar (later part) will refresh this state when the AI edits the board.

## Test IDs / a11y hooks

Used by tests: `data-testid` `column-<id>` and `card-<id>`; `aria-label`s "Column title",
"Delete <title>".

## Commands

```bash
npm install
npm run dev            # dev server on :3000 (UI only; no backend, so no auth/persistence)
npm run build          # static export -> out/
npm run test:unit      # vitest run
npm run test:e2e       # playwright; needs the app running on :8000 (scripts/start.sh)
npm run lint
```

E2E runs against the full stack (backend serving the export), not the dev server. Start the
container first, then `npm run test:e2e`. Override the target with `SERVED_URL`.
