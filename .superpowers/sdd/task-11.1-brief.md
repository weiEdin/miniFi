### Task 11.1: Add navigation header

**Files:**
- Create: `web/src/components/layout/Header.tsx`
- Modify: `web/src/App.tsx`

**Interfaces:**
- Consumes: React Router
- Produces: Header component with navigation

- [ ] **Step 1: Create Header component**

```tsx
// web/src/components/layout/Header.tsx
import { Link, useLocation } from 'react-router-dom';
import { Button } from '../ui/button';

const navItems = [
  { path: '/', label: 'Dashboard' },
  { path: '/assets', label: 'Assets' },
  { path: '/rules', label: 'Rules' },
  { path: '/reports', label: 'Reports' },
  { path: '/settings', label: 'Settings' },
];

export function Header() {
  const location = useLocation();

  return (
    <header className="border-b bg-background">
      <div className="container mx-auto px-4 py-4 flex items-center justify-between">
        <Link to="/" className="text-2xl font-bold">
          MiniFi
        </Link>
        <nav className="flex items-center gap-2">
          {navItems.map((item) => (
            <Button
              key={item.path}
              variant={location.pathname === item.path ? 'default' : 'ghost'}
              asChild
            >
              <Link to={item.path}>{item.label}</Link>
            </Button>
          ))}
        </nav>
      </div>
    </header>
  );
}
```

- [ ] **Step 2: Update App.tsx with Header**

```tsx
// web/src/App.tsx
import { Header } from './components/layout/Header';

// In the JSX:
<div className="min-h-screen bg-background">
  <Header />
  <main className="container mx-auto px-4 py-8">
    <Routes>
      {/* routes */}
    </Routes>
  </main>
</div>
```

- [ ] **Step 3: Commit**

```bash
git add web/src/
git commit -m "feat: add navigation header"
```

