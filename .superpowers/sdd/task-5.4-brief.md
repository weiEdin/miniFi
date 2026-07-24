### Task 5.4: Install other dependencies

**Files:**
- Modify: `web/package.json`

**Interfaces:**
- Consumes: npm packages
- Produces: Configured dependencies

- [ ] **Step 1: Install dependencies**

```bash
cd /Users/wei/aiproject/opencode/miniFi/web
npm install @tanstack/react-query zustand react-router-dom recharts
npm install -D @types/react-router-dom
```

- [ ] **Step 2: Commit**

```bash
git add web/package.json web/package-lock.json
git commit -m "feat: install frontend dependencies"
```

