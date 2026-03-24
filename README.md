# Monopoly Online

A full-featured, real-time multiplayer Monopoly game playable in the browser. Multiple players join from separate tabs or devices and play through WebSockets — the server is authoritative for all game logic.

![Monopoly Board](https://img.shields.io/badge/game-monopoly-green) ![Python](https://img.shields.io/badge/backend-Python%203.12-blue) ![Next.js](https://img.shields.io/badge/frontend-Next.js%2014-black)

---

## Features

- **Real-time multiplayer** — WebSocket-based, all players see every move instantly
- **Full Monopoly rules** — buying, building, trading, mortgaging, auctions, jail, cards, bankruptcy
- **Animated board** — player tokens step across each space as they move
- **Property ownership badges** — initials badge on every owned property
- **Card reveal** — Chance / Community Chest cards shown to all with the drawer's name
- **Rich notifications** — toasts for rent collected, property bought, jail, tax, turn changes
- **Build / Sell modal** — only shows properties where the player has a monopoly
- **Deed inspector** — click any space to view rent table, ownership, buildings
- **Persistence** — game state saved to SQLite after every action; unfinished games survive server restarts
- **Reconnection** — players can refresh or rejoin by name and resume exactly where they left off

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | Next.js 14 (App Router), TypeScript, Tailwind CSS |
| State management | Zustand |
| Backend | Python 3.12, FastAPI, uvicorn |
| Real-time | WebSockets (FastAPI native) |
| Data models | Pydantic v2 |
| Persistence | SQLite (stdlib `sqlite3`, WAL mode) |
| Package managers | pnpm (frontend), uv (backend) |

---

## Project Structure

```
monopoly/
├── frontend/                  # Next.js app
│   └── src/
│       ├── app/               # Pages (lobby, game room)
│       ├── components/
│       │   ├── board/         # Board grid, spaces, animated tokens
│       │   ├── center/        # Dice, action buttons, card reveal
│       │   ├── modals/        # Auction, trade, mortgage, build, deed
│       │   ├── sidebar/       # Player list with property cards
│       │   └── ui/            # Toast notifications
│       ├── hooks/             # useWebSocket, useGameActions
│       ├── store/             # Zustand stores (gameStore, uiStore)
│       ├── lib/               # Static board data, constants
│       └── types/             # Shared TypeScript types
│
└── backend/                   # FastAPI server
    └── app/
        ├── engine/            # Game logic
        │   ├── game.py        # GameEngine state machine
        │   ├── actions.py     # Buy, build, mortgage handlers
        │   ├── auction.py     # English auction engine
        │   ├── bankruptcy.py  # Asset liquidation
        │   ├── cards.py       # Shuffled card decks (serializable)
        │   ├── rent.py        # Rent calculator
        │   └── trade.py       # Trade negotiation
        ├── models/            # Pydantic models
        ├── rooms/             # Room & connection managers
        ├── persistence.py     # SQLite save/load
        └── main.py            # FastAPI app, WebSocket endpoint
```

---

## Getting Started

### Prerequisites

- Node.js 18+ and [pnpm](https://pnpm.io/installation)
- Python 3.12+ and [uv](https://docs.astral.sh/uv/getting-started/installation/)

### Backend

```bash
cd backend
uv sync
uv run uvicorn app.main:app --reload --port 8000
```

The server starts at `http://localhost:8000`. The SQLite database (`monopoly.db`) is created automatically in the `backend/` directory.

### Frontend

```bash
cd frontend
pnpm install
pnpm dev
```

The app starts at `http://localhost:3000`.

> **Note:** The frontend expects the backend at `ws://localhost:8000`. Override with the `NEXT_PUBLIC_WS_URL` environment variable in `.env.local`.

---

## How to Play

1. Open `http://localhost:3000` in two or more browser tabs
2. **Tab 1** — enter a name, create a room
3. **Tab 2+** — enter a name, join the room with the room ID
4. The host clicks **Start Game** once everyone is in
5. Play proceeds clockwise; the active player's panel shows the available actions

### Key Actions

| Action | When |
|--------|------|
| Roll Dice | Start of your turn |
| Buy / Decline | After landing on an unowned property |
| Build / Sell | During Free Action (if you own a full color group) |
| Mortgage / Unmortgage | During Free Action |
| Trade | During Free Action |
| End Turn | After any free actions |

### Reconnecting

If you close the tab or lose connection, simply reopen the room URL and enter the **same name**. The server will restore your player and sync the full game state.

---

## Game Rules Implemented

- $1,500 starting cash per player
- Pass GO → collect $200
- Color monopoly doubles unimproved rent
- Even-building rule (max 1 house difference within a color group)
- 32 houses / 12 hotels in the bank
- Railroad rent: $25 / $50 / $100 / $200 (1–4 owned)
- Utility rent: 4× / 10× dice roll (1–2 owned)
- Income Tax: flat $200 **or** 10% of total assets (player's choice)
- Luxury Tax: $100 flat
- Mortgage value returned; unmortgage costs principal + 10%
- Trading a mortgaged property triggers immediate 10% fee to bank
- Jail: escape by rolling doubles, paying $50, or using a Get Out of Jail Free card
- 3 consecutive doubles → Go to Jail
- Bankruptcy to player: all assets transfer to creditor
- Bankruptcy to bank: all properties go to auction
- English auction: bidding starts at $1, last bidder wins

---

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `NEXT_PUBLIC_WS_URL` | `ws://localhost:8000` | WebSocket server URL |
| `MONOPOLY_DB` | `monopoly.db` | SQLite database file path |

---

## Development

### Running tests (backend)

```bash
cd backend
uv run pytest app/tests/ -v
```

### WebSocket message protocol

All client→server messages have an `action` field. All server→client messages have an `event` field. See [`frontend/src/types/ws.ts`](frontend/src/types/ws.ts) for the full union types.
