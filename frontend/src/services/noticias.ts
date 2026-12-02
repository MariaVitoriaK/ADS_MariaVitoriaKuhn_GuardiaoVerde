// Funções de acesso à API usadas pelas páginas de notícias.
import api from './api'; // Sua instância configurada do Axios

export const fetchNoticias = async () => {
    // Busca a lista completa publicada no feed.
    const response = await api.get('/noticias/');
    return response.data;
};

export const fetchNoticia = async (idNoticia: number) => {
    // Busca uma notícia pelo identificador, incluindo seus comentários.
    const response = await api.get(`/noticias/${idNoticia}`);
    return response.data;
};

export const createNoticia = async (dados: { titulo: string; conteudo: string; imagem?: string }) => {
    // Envia para o backend os dados necessários para publicar uma nova notícia.
    const response = await api.post('/noticias/', dados);
    return response.data;
};

export const toggleCurtirNoticia = async (idNoticia: number) => {
    // Solicita ao backend que adicione ou remova a curtida do usuário atual.
    const response = await api.post(`/noticias/${idNoticia}/curtir`);
    return response.data;
};

export const createComentario = async (idNoticia: number, texto: string) => {
    // Publica o texto digitado como comentário da notícia informada.
    const response = await api.post(`/noticias/${idNoticia}/comentarios`, { texto });
    return response.data;
};