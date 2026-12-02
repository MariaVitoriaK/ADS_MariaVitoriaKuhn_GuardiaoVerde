// Tipos, rótulos e persistência local usada pelo fluxo de denúncias.
export type DenunciaStatus = 'pendente' | 'aceita' | 'em_andamento' | 'resolvida' | 'recusada';

export interface HistoricoDenuncia {
    id_historico: number;
    id_denuncia: number;
    status_anterior: DenunciaStatus;
    novo_status: DenunciaStatus;
    observacao: string;
    data_alteracao: string;
    autor_nome?: string;
    autor_username?: string;
}

export interface Denuncia {
    id_denuncia: number;
    id_usuario: number;
    id_cliente?: string | null;
    email_usuario?: string;
    email_verificado?: boolean;
    titulo: string;
    descricao: string;
    categoria: string;
    localizacao: string;
    cidade: string;
    estado: string;
    latitude: string;
    longitude: string;
    data_ocorrencia: string;
    gravidade: string;
    status: DenunciaStatus;
    data_registro: string;
    fotos: string[];
    historico: HistoricoDenuncia[];
}

export const statusLabels: Record<DenunciaStatus, string> = {
    pendente: 'Pendente',
    aceita: 'Aceita',
    em_andamento: 'Em andamento',
    resolvida: 'Resolvida',
    recusada: 'Recusada',
};

export const criaHistorico = (
    idDenuncia: number,
    statusAnterior: DenunciaStatus,
    novoStatus: DenunciaStatus,
    observacao: string,
    dataAlteracao: string,
    autor?: { nome?: string; username?: string },
): HistoricoDenuncia => ({
    id_historico: Date.now() + Math.floor(Math.random() * 1000),
    id_denuncia: idDenuncia,
    status_anterior: statusAnterior,
    novo_status: novoStatus,
    observacao,
    data_alteracao: dataAlteracao,
    autor_nome: autor?.nome,
    autor_username: autor?.username,
});

export const initialDenuncias: Denuncia[] = [];
const STORAGE_KEY = 'guardiaverde_denuncias';

export const getStoredDenuncias = (): Denuncia[] => {
    // Recupera as denúncias do localStorage e limpa dados antigos de demonstração.
    if (typeof window === 'undefined') {
        return initialDenuncias;
    }

    const raw = window.localStorage.getItem(STORAGE_KEY);
    if (!raw) {
        return initialDenuncias;
    }

    try {
        const parsed = JSON.parse(raw) as Denuncia[];
        if (!Array.isArray(parsed)) {
            window.localStorage.removeItem(STORAGE_KEY);
            return initialDenuncias;
        }

        const temDenunciasMockadas = parsed.some((item) => item.id_usuario === 101 || item.id_usuario === 102);
        if (temDenunciasMockadas) {
            window.localStorage.removeItem(STORAGE_KEY);
            return initialDenuncias;
        }

        return parsed;
    } catch {
        window.localStorage.removeItem(STORAGE_KEY);
        return initialDenuncias;
    }
};

export const persistDenuncias = (denuncias: Denuncia[]) => {
    // Persiste a lista atual no navegador para manter o fallback sem backend disponível.
    // Cria uma entrada de auditoria usada para registrar uma mudança de status no frontend.
    if (typeof window !== 'undefined') {
        window.localStorage.setItem(STORAGE_KEY, JSON.stringify(denuncias));
    }
};