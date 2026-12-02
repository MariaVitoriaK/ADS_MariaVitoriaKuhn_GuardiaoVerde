// Estado global de sessão: persiste token e usuário no navegador.
import { createContext, useCallback, useEffect, useState } from 'react';
import type { ReactNode } from 'react';

interface UserSession {
    email: string;
    role: 'admin' | 'user';
    nome?: string;
    username?: string;
    foto_perfil?: string | null;
    administrador_principal?: boolean;
    email_verificado?: boolean;
}

interface AuthContextData {
    signed: boolean;
    user: UserSession | null;
    isAdmin: boolean;
    isAdminPrincipal: boolean;
    login: (token: string, user?: UserSession | string) => void;
    logout: () => void;
    updateUser: (user: Partial<UserSession>) => void;
}

const readStoredUser = (): UserSession | null => {
    // Restaura os dados do usuário salvo pelo navegador e evita falha se o JSON estiver inválido.
    try {
        const rawUser = localStorage.getItem('user');
        if (!rawUser) return null;
        return JSON.parse(rawUser) as UserSession;
    } catch {
        return null;
    }
};

export const AuthContext = createContext<AuthContextData>({} as AuthContextData);

export const AuthProvider = ({ children }: { children: ReactNode }) => {
    // Inicializa token e usuário a partir do armazenamento local para manter a sessão após recarregar.
    const [token, setToken] = useState<string | null>(localStorage.getItem('token'));
    const [user, setUser] = useState<UserSession | null>(readStoredUser());

    useEffect(() => {
        // Quando o token muda, sincroniza o estado interno com o usuário persistido.
        if (!token) {
            setUser(null);
            return;
        }

        const storedUser = readStoredUser();
        if (storedUser) setUser(storedUser);
    }, [token]);

    const login = (newToken: string, userData?: UserSession | string) => {
        // Normaliza os dados recebidos, salva token/perfil no navegador e atualiza o contexto.
        const nextUser: UserSession | null = typeof userData === 'string'
            ? {
                email: userData.trim(),
                role: userData.trim().toLowerCase() === 'admin@email.com' ? 'admin' : 'user',
                administrador_principal: userData.trim().toLowerCase() === 'admin@email.com',
                email_verificado: userData.trim().toLowerCase() === 'admin@email.com',
            }
            : userData ?? null;

        if (nextUser && (nextUser.role === 'admin' || nextUser.email?.toLowerCase() === 'admin@email.com')) {
            nextUser.email_verificado = true;
        }

        localStorage.setItem('token', newToken);
        if (nextUser) {
            localStorage.setItem('user', JSON.stringify(nextUser));
        }
        setToken(newToken);
        setUser(nextUser);
    };

    const logout = () => {
        // Remove todas as credenciais persistidas e encerra a sessão da interface.
        localStorage.removeItem('token');
        localStorage.removeItem('user');
        setToken(null);
        setUser(null);
    };

    const updateUser = useCallback((userData: Partial<UserSession>) => {
        // Mescla alterações parciais no usuário atual e persiste o novo estado.
        setUser((currentUser) => {
            if (!currentUser) return currentUser;
            const updatedUser = { ...currentUser, ...userData };
            localStorage.setItem('user', JSON.stringify(updatedUser));
            return updatedUser;
        });
    }, []);

    return (
        <AuthContext.Provider value={{
            signed: !!token,
            user,
            isAdmin: user?.role === 'admin' || user?.email.toLowerCase() === 'admin@email.com',
            isAdminPrincipal: user?.administrador_principal === true || user?.email.toLowerCase() === 'admin@email.com',
            login,
            logout,
            updateUser,
        }}>
            {children}
        </AuthContext.Provider>
    );
};