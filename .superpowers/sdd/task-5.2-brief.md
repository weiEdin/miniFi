### Task 5.2: Install and configure Tailwind CSS

**Files:**
- Modify: `web/package.json`
- Create: `web/tailwind.config.js`
- Create: `web/src/index.css`

**Interfaces:**
- Consumes: Tailwind CSS
- Produces: Configured Tailwind

- [ ] **Step 1: Install Tailwind**

```bash
cd /Users/wei/aiproject/opencode/miniFi/web
npm install -D tailwindcss @tailwindcss/vite
```

- [ ] **Step 2: Configure Vite**

```typescript
// web/vite.config.ts
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'

export default defineConfig({
  plugins: [react(), tailwindcss()],
  server: {
    proxy: {
      '/api': 'http://localhost:8000'
    }
  }
})
```

- [ ] **Step 3: Add Tailwind to CSS**

```css
/* web/src/index.css */
@import "tailwindcss";
```

- [ ] **Step 4: Commit**

```bash
git add web/
git commit -m "feat: configure Tailwind CSS"
```

