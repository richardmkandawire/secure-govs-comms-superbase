# Secure Digital Communication Platform Frontend

React single-page application for the Secure Digital Communication Platform. It provides the user-facing dashboards and workflows for messaging, files, account security, permissions, and administration.

## Stack

- React 19
- Vite 8
- Material UI and Emotion
- Recharts for data visualizations

## Requirements

- Node.js version supported by Vite 8
- npm
- The backend running locally at `http://127.0.0.1:8000` for API-backed workflows

## Local setup

Run these commands from the frontend repository root, the directory containing `package.json`:

```powershell
npm install
npm run dev
```

Open the URL printed by Vite (by default, `http://localhost:5173`). The Vite development server proxies `/api`, `/accounts`, `/static`, `/media`, and `/ws` to the backend at `http://127.0.0.1:8000`. Start the backend separately; see the backend repository README for database and environment setup.

## Available scripts

```powershell
npm run dev     # Start the Vite development server
npm run lint    # Run ESLint
npm run build   # Create the production bundle in dist/
npm run preview # Serve the production bundle locally
```

There is currently no frontend test script configured in `package.json`.

## Configuration and deployment

The API is accessed through same-origin `/api` paths, with the local Vite proxy configured in `vite.config.js`. For deployment, serve the built `dist/` files from a web server and configure the production web server to route API, authentication, media, and WebSocket requests to the backend. Do not use the Vite development server as a production server.
