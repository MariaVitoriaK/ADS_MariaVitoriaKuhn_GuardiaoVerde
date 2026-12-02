// Cliente HTTP central: configura a URL da API e anexa o token em cada requisição.
import axios from 'axios';

const api = axios.create({
    baseURL: 'http://localhost:8000',
});

// Interceptor para adicionar o token
api.interceptors.request.use((config) => {
    // Antes de cada chamada, adiciona o Bearer token salvo pelo login.
    const token = localStorage.getItem('token');
    if (token && !config.headers.Authorization) config.headers.Authorization = `Bearer ${token}`;
    return config;
});

export const updateProfile = (data: { nome?: string; username?: string; email?: string }) => api.put('/usuarios/me', data);
// Atualiza os dados básicos do perfil.
export const getCurrentUser = (token?: string) => api.get('/usuarios/me', token
    ? { headers: { Authorization: `Bearer ${token}` } }
    : undefined);
export const requestEmailVerification = () => api.post('/usuarios/me/verificar-email');
// Solicita a geração e o envio de um código de verificação.
export const confirmEmailVerification = (codigo: string) => api.post('/usuarios/me/verificar-email/confirmar', { codigo });
// Envia o código digitado para confirmação do e-mail.
export const updateProfilePhoto = (formData: FormData) => api.put('/usuarios/me/foto', formData, {
    headers: { 'Content-Type': 'multipart/form-data' }
});
// Atualiza a foto de perfil usando dados multipart/form-data.
export const updatePassword = (data: { senha_atual: string; nova_senha: string }) => api.put('/usuarios/me/senha', data);
// Troca a senha exigindo a senha atual.
export const deleteAccount = () => api.delete('/usuarios/me');
// Exclui a conta autenticada.
export const getUsers = () => api.get('/usuarios/');
// Consulta as contas disponíveis para administradores.
export const getDenuncias = () => api.get('/denuncias/');
// Consulta todas as denúncias.
export const getMinhasDenuncias = () => api.get('/denuncias/me');
// Consulta apenas as denúncias do usuário autenticado.
export const createDenuncia = (data: Record<string, unknown>) => api.post('/denuncias/', data);
// Envia os dados de uma nova denúncia.
export const updateDenunciaStatus = (id: number, status: string, observacao: string) => api.post(`/denuncias/${id}/status`, null, {
    params: {
        novo_status: status,
        observacao,
    },
});
// Solicita alteração de status e registra uma observação administrativa.
export interface AdminAccountInput {
    nome: string;
    username: string;
    email: string;
    senha: string;
}
export const createAdminAccount = (data: AdminAccountInput) => api.post('/usuarios/administradores', data);
// Cria um novo administrador secundário.
export const deleteAdminAccount = (id: number) => api.delete(`/usuarios/${id}`);
// Exclui um administrador secundário pelo identificador.
export type BloqueioDuracao = '30_dias' | '90_dias' | 'permanente';

export const updateUserStatus = (
    id: number,
    status: 'ativo' | 'inativo' | 'banido',
    duracao?: BloqueioDuracao,
) => api.put(`/usuarios/${id}/status`, { status, duracao });
// Altera estado da conta e, no caso de banimento, define sua duração.

export default api;