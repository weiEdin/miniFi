### Task 5.3: Install shadcn/ui

**Files:**
- Modify: `web/package.json`
- Create: `web/components.json`
- Create: `web/src/components/ui/` directory

**Interfaces:**
- Consumes: shadcn/ui
- Produces: Configured shadcn/ui

- [ ] **Step 1: Initialize shadcn/ui**

```bash
cd /Users/wei/aiproject/opencode/miniFi/web
npx shadcn@latest init
```

- [ ] **Step 2: Add base components**

```bash
npx shadcn@latest add button card badge dialog form input select tabs
```

- [ ] **Step 3: Commit**

```bash
git add web/
git commit -m "feat: initialize shadcn/ui"
```

