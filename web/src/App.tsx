import { BrowserRouter, Routes, Route } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { Header } from './components/layout/Header';
import { Dashboard } from './pages/Dashboard';
import { Assets } from './pages/Assets';
import { AssetAccounts } from './pages/AssetAccounts';
import { Liabilities } from './pages/Liabilities';
import { LiabilityAccounts } from './pages/LiabilityAccounts';
import { Accounts } from './pages/Accounts';
import { AccountDetail } from './pages/AccountDetail';
import { AddAccount } from './pages/AddAccount';
import { Rules } from './pages/Rules';
import { Reports } from './pages/Reports';
import { Settings } from './pages/Settings';
import { Synchronizers } from './pages/Synchronizers';
import { PositionDetail } from './pages/PositionDetail';

const queryClient = new QueryClient();

function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        <div className="min-h-screen bg-background">
          <Header />
          <main className="container mx-auto px-4 py-8">
            <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/assets" element={<Assets />} />
            <Route path="/assets/:assetType" element={<AssetAccounts />} />
            <Route path="/liabilities" element={<Liabilities />} />
            <Route path="/liabilities/:liabilityType" element={<LiabilityAccounts />} />
            <Route path="/accounts" element={<Accounts />} />
            <Route path="/accounts/:id" element={<AccountDetail />} />
            <Route path="/accounts/new" element={<AddAccount />} />
            <Route path="/rules" element={<Rules />} />
            <Route path="/reports" element={<Reports />} />
            <Route path="/settings" element={<Settings />} />
            <Route path="/synchronizers" element={<Synchronizers />} />
            <Route path="/positions/:id" element={<PositionDetail />} />
            </Routes>
          </main>
        </div>
      </BrowserRouter>
    </QueryClientProvider>
  );
}

export default App;
