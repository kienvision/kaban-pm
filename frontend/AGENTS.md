# Frontend

A client-only Next.js demo of the single-board Kanban. No persistence, no auth, no backend calls yet. State lives in React and resets on reload. Later plan parts make it statically exported, gate it behind sign-in, and wire it to the FastAPI backend.

## Stack

- Next.js 16 (App Router) + React 19, TypeScript (strict)
- Tailwind CSS v4 (via `@tailwindcss/postcss`), design tokens in `src/app/globals.css`
- `@dnd-kit/core` + `@dnd-kit/sortable` for drag and drop
- Vitest + Testing Library (unit), Playwright (e2e)
- `next/font/google`: Space Grotesk (display) and Manrope (body)

## Layout

- `src/app/layout.tsx` - root layout, fonts, metadata
- `src/app/page.tsx` - renders `<KanbanBoard />`
- `src/app/globals.css` - Tailwind import + CSS custom properties for the color scheme
- `src/components/`
  - `AppShell.tsx` - client auth gate. On mount calls `getMe()`; renders a loading state, then `LoginForm` (logged out) or `KanbanBoard` with a logout handler (logged in)
  - `LoginForm.tsx` - sign-in form (username/password) posting via `lib/api.ts`; shows an error on failure
  - `KanbanBoard.tsx` - owns all board state via `useState`, seeded from `initialData`. Holds the `DndContext`, drag overlay, all mutation handlers (move, rename column, add card, delete card), and an optional logout button (`onLogout` prop)
  - `KanbanColumn.tsx` - a droppable column; renders its cards in a `SortableContext`, an inline-editable title `<input>`, and the `NewCardForm`
  - `KanbanCard.tsx` - a sortable card (title, details, Remove button)
  - `KanbanCardPreview.tsx` - non-interactive card rendering used inside the `DragOverlay`
  - `NewCardForm.tsx` - collapsible add-card form (title + details), local form state
- `src/lib/api.ts` - backend client (`getMe`, `login`, `logout`); same-origin fetch so the session cookie is sent automatically
- `src/lib/kanban.ts` - core data model and pure logic:
  - Types: `Card { id, title, details }`, `Column { id, title, cardIds[] }`, `BoardData { columns[], cards: Record<id,Card> }`
  - `initialData` - 5 fixed columns (Backlog, Discovery, In Progress, Review, Done) with sample cards
  - `moveCard(columns, activeId, overId)` - pure reorder/move logic (within and across columns)
  - `createId(prefix)` - client-side id generator
- `src/test/` - Vitest setup (`setup.ts` imports jest-dom; `vitest.d.ts` types)

## Data model notes

- Cards are stored normalized: `cards` is a lookup keyed by id, columns hold ordered `cardIds`. This shape is what the backend will persist as a JSON document per user.
- Columns are fixed in count (5) but renamable; titles are free text.

## Tests

- Unit: `src/lib/kanban.test.ts` (move logic), `src/components/KanbanBoard.test.tsx`. Run `npm run test:unit`.
- E2E: `tests/kanban.spec.ts` (load board, add card, drag card between columns). Run `npm run test:e2e` (Playwright boots `next dev` on 127.0.0.1:3000).
- Config: `vitest.config.ts` (jsdom, `@` alias to `src`, includes only `src/**`), `playwright.config.ts`.

## Scripts

- `npm run dev` - dev server
- `npm run build` - production build
- `npm run test:unit` / `test:e2e` / `test:all`
- `npm run lint` - eslint

## Build / serving

- `next.config.ts` sets `output: "export"`; `npm run build` produces a static site in `out/`.
- The backend serves `out/` at `/` (the Docker build copies it into the backend's `static/` dir). See `backend/AGENTS.md`.

## Known gaps (addressed by later plan parts)

- No card editing UI (only add/move/delete + column rename) - to be added
- Board is not yet persisted (still client-only `initialData`); no AI integration yet
