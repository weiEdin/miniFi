import { Link, useLocation } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { Button } from '../ui/button';

const navItems = [
  { path: '/', key: 'dashboard' },
  { path: '/assets', key: 'assets' },
  { path: '/liabilities', key: 'liabilities' },
  { path: '/accounts', key: 'accounts' },
  { path: '/rules', key: 'rules' },
  { path: '/reports', key: 'reports' },
  { path: '/synchronizers', key: 'sync' },
  { path: '/settings', key: 'settings' },
];

export function Header() {
  const location = useLocation();
  const { t } = useTranslation('common');

  return (
    <header className="border-b bg-background">
      <div className="container mx-auto px-4 py-4 flex items-center justify-between">
        <Link to="/" className="text-2xl font-bold">
          {t('appName')}
        </Link>
        <nav className="flex items-center gap-2">
          {navItems.map((item) => (
            <Link
              key={item.path}
              to={item.path}
            >
              <Button
                variant={location.pathname === item.path ? 'default' : 'ghost'}
              >
                {t(`nav.${item.key}`)}
              </Button>
            </Link>
          ))}
        </nav>
      </div>
    </header>
  );
}
