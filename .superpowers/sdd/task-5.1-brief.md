### Task 5.1: Initialize Vite React project

**Files:**
- Create: `web/` directory
- Create: `web/package.json`
- Create: `web/vite.config.ts`
- Create: `web/tsconfig.json`

**Interfaces:**
- Consumes: Node.js, npm
- Produces: Working Vite project

- [ ] **Step 1: Create Vite project**

```bash
cd /Users/wei/aiproject/opencode/miniFi
npm create vite@latest web -- --template react-ts
cd web
npm install
```

- [ ] **Step 2: Verify project runs**

```bash
npm run dev
# Should start on http://localhost:5173
```

- [ ] **Step 3: Commit**

```bash
git add web/
git commit -m "feat: initialize Vite React TypeScript project"
```

