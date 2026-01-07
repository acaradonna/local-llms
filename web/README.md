# Local LLM Web Interface

Modern web interface for chatting with local Hugging Face models.

## Quick Start

### First Time Setup

```bash
# Install dependencies
npm install
```

### Development

```bash
# Start dev server (make sure backend is running on port 8000)
npm run dev
```

Open http://localhost:5173 in your browser.

### Build for Production

```bash
npm run build
```

Built files will be in `dist/`.

## Features

- Real-time streaming chat interface
- Model selection with recommendations
- Adjustable generation parameters (temperature, max tokens)
- Message history with localStorage persistence
- Responsive design with Tailwind CSS
- TypeScript for type safety

## Tech Stack

- **Vite**: Fast build tool and dev server
- **React 18**: UI framework
- **TypeScript**: Type safety
- **Tailwind CSS**: Utility-first CSS

## Project Structure

```
src/
├── api/
│   └── client.ts          # Backend API client
├── components/
│   ├── ChatInput.tsx      # Message input component
│   ├── ChatMessage.tsx    # Message bubble component
│   └── ModelSelector.tsx  # Model dropdown
├── pages/
│   └── Chat.tsx           # Main chat page
├── state/
│   └── useChatStore.ts    # State management
├── types.ts               # TypeScript types
├── App.tsx                # Root component
├── main.tsx               # Entry point
└── index.css              # Global styles
```

## Configuration

The Vite dev server proxies `/api` requests to `http://localhost:8000` (configured in `vite.config.ts`).

## Development Tips

- Hot Module Replacement (HMR) is enabled for instant updates
- Check browser console for errors
- Backend must be running for API calls to work
- State is persisted to localStorage automatically

