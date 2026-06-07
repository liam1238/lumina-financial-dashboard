import { CssBaseline, ThemeProvider } from '@mui/material';
import { Route, Routes } from 'react-router-dom';

import AppShell from '@/components/AppShell';
import ClientsPage from '@/pages/ClientsPage';
import PortfolioPage from '@/pages/PortfolioPage';
import UploadPage from '@/pages/UploadPage';
import { theme } from '@/theme';

export default function App() {
  return (
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <AppShell>
        <Routes>
          <Route path="/" element={<UploadPage />} />
          <Route path="/clients" element={<ClientsPage />} />
          <Route path="/clients/:id" element={<PortfolioPage />} />
        </Routes>
      </AppShell>
    </ThemeProvider>
  );
}
