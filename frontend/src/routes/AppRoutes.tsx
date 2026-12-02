// Centraliza o mapa de páginas públicas, protegidas e administrativas.
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import Home from '../pages/Home';
import Login from '../pages/Login';
import Cadastro from '../pages/Cadastro';
import Perfil from '../pages/Perfil';
import Dashboard from '../pages/Dashboard';
import DenunciarPage from '../pages/DenunciarPage';
import AdminPanel from '../pages/AdminPanel';
import AdminDenunciasPage from '../pages/AdminDenunciasPage';
import AdminReportsPage from '../pages/AdminReportsPage';
import NoticiaPage from '../pages/NoticiaPage';
import OngsPage from '../pages/OngsPage';
import PrivateRoute from './PrivateRoute';

function App() {
    // Associa cada URL às suas páginas e envolve áreas protegidas pela regra de sessão/perfil.
    return (
        <Router>
            <Routes>
                <Route path="/" element={<Login />} />
                <Route path="/login" element={<Login />} />
                <Route path="/cadastro" element={<Cadastro />} />

                <Route element={<PrivateRoute />}>
                    <Route path="/home" element={<Home />} />
                    <Route path="/perfil" element={<Perfil />} />
                    <Route path="/dashboard" element={<Dashboard />} />
                    <Route path="/denunciar" element={<DenunciarPage />} />
                    <Route path="/ongs" element={<OngsPage />} />
                    <Route path="/noticias/:id" element={<NoticiaPage />} />
                </Route>

                <Route element={<PrivateRoute adminOnly />}>
                    <Route path="/admin" element={<AdminPanel />} />
                    <Route path="/admin/denuncias" element={<AdminDenunciasPage />} />
                    <Route path="/admin/relatorios" element={<AdminReportsPage />} />
                </Route>
            </Routes>
        </Router>
    );
}

export default App;