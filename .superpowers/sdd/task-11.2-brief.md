
**Files:**
- Modify: `web/src/index.css`

**Interfaces:**
- Consumes: Tailwind CSS
- Produces: Responsive styles

- [ ] **Step 1: Add responsive utilities**

```css
/* web/src/index.css */
@import "tailwindcss";

@layer base {
  :root {
    --background: 0 0% 100%;
    --foreground: 222.2 84% 4.9%;
    --card: 0 0% 100%;
    --card-foreground: 222.2 84% 4.9%;
    --primary: 238.7 83.5% 66.7%;
    --primary-foreground: 210 40% 98%;
    --secondary: 210 40% 96.1%;
    --secondary-foreground: 222.2 47.4% 11.2%;
    --muted: 210 40% 96.1%;
    --muted-foreground: 215.4 16.3% 46.9%;
    --accent: 210 40% 96.1%;
    --accent-foreground: 222.2 47.4% 11.2%;
    --destructive: 0 84.2% 60.2%;
    --destructive-foreground: 210 40% 98%;
    --border: 214.3 31.8% 91.4%;
    --input: 214.3 31.8% 91.4%;
    --ring: 238.7 83.5% 66.7%;
  }
}

@layer base {
  * {
    @apply border-border;
  }
  body {
    @apply bg-background text-foreground;
  }
}
```

- [ ] **Step 2: Commit**

```bash
git add web/src/index.css
git commit -m "feat: add responsive styles and theme"
```

---

## Summary

**Total Tasks:** 24 tasks across 11 phases

**Estimated Time:** 13.5 days

**Deliverables:**
- Backend: RuleEngine, WriteLayer, API endpoints, Analyzers integration
- Frontend: Dashboard, Assets, Account Detail, Rules, Import, Reports, Settings pages
