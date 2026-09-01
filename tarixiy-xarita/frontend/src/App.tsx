/** Marshrutlar. Admin bo'limi alohida chunk sifatida lazy yuklanadi. */

import { Suspense, lazy } from 'react';
import { Navigate, Route, Routes } from 'react-router-dom';
import ExplorerPage from './pages/ExplorerPage';
import { Loading } from './components/States';
import { useAuth } from './state/auth';

const AdminLoginPage = lazy(() => import('./pages/admin/AdminLoginPage'));
const AdminLayout = lazy(() => import('./pages/admin/AdminLayout'));
const DashboardPage = lazy(() => import('./pages/admin/DashboardPage'));
const CountriesPage = lazy(() => import('./pages/admin/CountriesPage'));
const CountryEditPage = lazy(() => import('./pages/admin/CountryEditPage'));
const ResourcePage = lazy(() => import('./pages/admin/ResourcePage'));
const SettingsPage = lazy(() => import('./pages/admin/SettingsPage'));

function RequireAuth({ children }: { children: JSX.Element }) {
  const { user, loading } = useAuth();
  if (loading) return <Loading label="Tekshirilmoqda…" />;
  if (!user) return <Navigate to="/admin/kirish" replace />;
  return children;
}

export default function App() {
  return (
    <Suspense fallback={<Loading />}>
      <Routes>
        <Route path="/" element={<ExplorerPage />} />
        <Route path="/admin/kirish" element={<AdminLoginPage />} />
        <Route
          path="/admin"
          element={
            <RequireAuth>
              <AdminLayout />
            </RequireAuth>
          }
        >
          <Route index element={<DashboardPage />} />
          <Route path="davlatlar" element={<CountriesPage />} />
          <Route path="davlatlar/:countryId" element={<CountryEditPage />} />
          <Route path="davrlar" element={<ResourcePage resource="periods" />} />
          <Route path="voqealar" element={<ResourcePage resource="events" />} />
          <Route path="shaxslar" element={<ResourcePage resource="figures" />} />
          <Route path="maqolalar" element={<ResourcePage resource="articles" />} />
          <Route path="manbalar" element={<ResourcePage resource="sources" />} />
          <Route path="rasmlar" element={<ResourcePage resource="images" />} />
          <Route path="kategoriyalar" element={<ResourcePage resource="categories" />} />
          <Route path="qatlamlar" element={<ResourcePage resource="snapshots" />} />
          <Route path="foydalanuvchilar" element={<ResourcePage resource="users" />} />
          <Route path="sozlamalar" element={<SettingsPage />} />
        </Route>
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </Suspense>
  );
}
