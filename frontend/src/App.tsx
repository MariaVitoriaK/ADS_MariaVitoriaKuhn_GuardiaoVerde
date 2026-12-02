// Componente raiz: normaliza estilos globais e delega a navegação às rotas.
import AppRoutes from './routes/AppRoutes';
import { CssBaseline } from '@mui/material';

function App() {
    // Componente raiz que aplica os estilos base e inicia o sistema de rotas.
  return (
    <>
      <CssBaseline /> {/* Reseta o CSS padrão do navegador e aplica a fonte do MUI */}
      <AppRoutes />
    </>
  );
}

export default App;