// Protege rotas exigindo login e, quando necessário, perfil administrativo.
import { useContext } from 'react';
import { Navigate, Outlet } from 'react-router-dom';
import { AuthContext } from '../contexts/AuthContext';

interface PrivateRouteProps {
    adminOnly?: boolean;
}

export default function PrivateRoute({ adminOnly = false }: PrivateRouteProps) {
    // Bloqueia rota sem sessão e redireciona usuários comuns fora da área administrativa.
    const { signed, isAdmin } = useContext(AuthContext);

    if (!signed) {
        return <Navigate to="/login" replace />;
    }

    if (adminOnly && !isAdmin) {
        return <Navigate to="/dashboard" replace />;
    }

    return <Outlet />;
}