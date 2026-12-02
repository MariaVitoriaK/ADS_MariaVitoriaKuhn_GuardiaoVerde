# Aprendendo o projeto Guardião Verde

Este arquivo é um guia didático para estudar o projeto. Ele explica a ideia do sistema, como as partes se conectam e onde cada coisa acontece no código.

A explicação foi feita em linguagem simples, como um roteiro de estudo. Quando um termo técnico aparece pela primeira vez, ele é explicado em seguida.

## 1. Apresentação do projeto

### Qual é o objetivo

O Guardião Verde é uma aplicação web para mobilização ambiental e gestão de denúncias. A ideia é permitir que uma pessoa:

- crie uma conta;
- faça login;
- registre uma ocorrência ambiental;
- acompanhe o andamento da denúncia;
- visualize notícias ambientais;
- curta e comente notícias;
- conheça ONGs ambientais;
- altere informações do próprio perfil.

O administrador também pode:

- gerenciar usuários;
- criar outros administradores, se tiver permissão principal;
- bloquear ou ativar contas;
- alterar o status das denúncias;
- publicar notícias;
- visualizar relatórios gerais.

### Problema que o sistema procura resolver

O projeto organiza em um único lugar situações que normalmente poderiam ficar espalhadas em mensagens, redes sociais ou contatos informais. O problema central é a falta de organização para registrar uma denúncia ambiental e acompanhar seu andamento.

No fluxo principal, o usuário registra o problema e o administrador passa a analisar, aceitar, acompanhar, concluir ou recusar a ocorrência.

### Quem usa o sistema

O sistema possui principalmente dois tipos de usuário:

- **Usuário comum:** cadastra-se, faz login, usa o perfil, vê notícias e cria denúncias.
- **Administrador:** possui permissões adicionais para gerenciar usuários, publicar notícias e alterar denúncias.

O arquivo [AuthContext.tsx](frontend/src/contexts/AuthContext.tsx) guarda no frontend quem está logado e se essa pessoa é administrador. O backend, em [security.py](Backend/app/core/security.py), confirma novamente essas permissões antes de executar ações protegidas.

### Principais funcionalidades

- Cadastro e login;
- sessão com token JWT;
- perfil com foto e senha;
- bloqueio temporário ou permanente de usuários;
- cadastro e acompanhamento de denúncias;
- mapa para selecionar coordenadas;
- alteração do status das denúncias pelo administrador;
- histórico de mudanças;
- envio de e-mails em algumas situações;
- publicação de notícias;
- curtidas e comentários;
- página com ONGs ambientais;
- painel administrativo e relatórios.

### Como o projeto está organizado

O projeto é dividido em duas partes principais:

```text
Usuário no navegador
        ↓
Frontend React
        ↓ chamadas HTTP
Backend FastAPI
        ↓
Banco de dados PostgreSQL
```

- O **frontend** mostra as telas e captura ações do usuário.
- O **backend** recebe as ações, valida regras e consulta ou salva dados.
- O **banco de dados** guarda usuários, denúncias, notícias e outros registros.

## 2. Tecnologias utilizadas

### Python

Python é a linguagem usada no backend. Neste projeto, ele é utilizado em todos os arquivos dentro da pasta `Backend/app`.

Responsabilidades principais:

- receber requisições HTTP;
- validar dados;
- consultar o banco;
- criar registros;
- controlar autenticação e permissões.

### FastAPI

FastAPI é o framework que transforma funções Python em uma API web. Uma API permite que o frontend peça informações e envie dados ao backend.

Exemplos:

- `POST /usuarios/` cria um usuário;
- `POST /auth/login` faz login;
- `POST /denuncias/` cria uma denúncia;
- `GET /noticias/` lista notícias.

O ponto de partida da API é [main.py](Backend/app/main.py). Ele cria o aplicativo FastAPI e registra os arquivos de rotas.

### Uvicorn

Uvicorn é o servidor usado para executar o FastAPI. Ele mantém a API disponível em uma porta de rede.

No projeto, a API normalmente fica em:

- `http://localhost:8000`
- documentação interativa em `http://localhost:8000/docs`

### SQLAlchemy

SQLAlchemy é uma biblioteca que permite conversar com o banco usando classes e objetos Python, em vez de escrever diretamente todas as consultas em SQL.

Neste projeto:

- [database.py](Backend/app/database.py) cria a conexão e as sessões;
- [models.py](Backend/app/models/models.py) define as classes que representam tabelas;
- os arquivos de rotas usam o banco por meio da sessão recebida em `Depends(get_db)`.

### Alembic

Alembic controla alterações no banco de dados. Chamamos essas alterações de **migrations**, ou migrações.

Pasta importante:

- [Backend/alembic](Backend/alembic)
- [env.py](Backend/alembic/env.py)
- [versions](Backend/alembic/versions)

As migrações permitem criar ou alterar tabelas sem apagar todo o banco manualmente.

### PostgreSQL

PostgreSQL é o banco de dados relacional usado pelo projeto por meio da variável `DATABASE_URL`.

Banco relacional significa que as informações são organizadas em tabelas relacionadas por IDs. Por exemplo:

- uma denúncia pertence a um usuário;
- uma notícia pode receber comentários;
- uma curtida pertence a uma notícia e a um usuário.

### Pydantic

Pydantic define formatos de dados esperados pela API.

Os arquivos em [Backend/app/schemas](Backend/app/schemas) são exemplos. Por exemplo:

- [UsuarioCreate](Backend/app/schemas/usuario.py) espera nome, username, e-mail e senha;
- [NoticiaCreate](Backend/app/schemas/noticia.py) espera título e conteúdo.

O Pydantic ajuda a validar o formato de dados antes que eles sejam usados.

### Argon2 e Passlib

As senhas não são guardadas diretamente como texto puro. O projeto usa Passlib com Argon2 para gerar um hash da senha.

Hash é uma representação de segurança que não permite recuperar facilmente a senha original. O arquivo [security.py](Backend/app/core/security.py) contém `get_password_hash` e `verify_password`.

### JWT e python-jose

JWT significa JSON Web Token. Depois do login, o backend cria um token que identifica o usuário nas próximas requisições.

O frontend guarda esse token no `localStorage`. Depois, o Axios envia o token no cabeçalho de autorização das requisições protegidas.

A função responsável pela criação está em [security.py](Backend/app/core/security.py).

### React

React é usado para construir a interface. Ele divide a tela em componentes reutilizáveis.

Neste projeto, quase cada tela está em um arquivo dentro de [frontend/src/pages](frontend/src/pages).

Exemplos:

- `Login` mostra a tela de login;
- `Cadastro` mostra o formulário de cadastro;
- `DenunciarPage` mostra o fluxo de denúncia;
- `FeedNoticias` mostra as notícias.

### TypeScript

TypeScript adiciona tipos ao JavaScript. Um tipo informa o formato esperado de uma informação.

Exemplo conceitual do projeto:

```text
DenunciaStatus pode ser pendente, aceita, em_andamento,
resolvida ou recusada.
```

Isso ajuda o editor a identificar possíveis erros antes da execução.

### Vite

Vite inicia e organiza o frontend durante o desenvolvimento. O arquivo [vite.config.ts](frontend/vite.config.ts) usa o plugin React.

Comandos definidos em [package.json](frontend/package.json):

- `npm run dev`: inicia o servidor de desenvolvimento;
- `npm run build`: verifica o TypeScript e gera a versão de produção;
- `npm run lint`: executa o Oxlint;
- `npm run preview`: mostra localmente a build de produção.

### Material UI

Material UI fornece componentes visuais prontos, como:

- botões;
- campos de texto;
- caixas de diálogo;
- tabelas;
- cartões;
- alertas;
- menus.

Eles aparecem em quase todas as páginas, principalmente [DenunciarPage.tsx](frontend/src/pages/DenunciarPage.tsx) e [AdminDenunciasPage.tsx](frontend/src/pages/AdminDenunciasPage.tsx).

### Axios

Axios é o cliente HTTP usado pelo frontend para se comunicar com a API.

A configuração principal está em [api.ts](frontend/src/services/api.ts):

- endereço base: `http://localhost:8000`;
- um interceptor lê o token salvo no navegador;
- o token é enviado automaticamente nas próximas chamadas.

Um interceptor é uma ação que o Axios executa automaticamente antes de enviar uma requisição.

### React Router

React Router controla as URLs da aplicação.

As rotas estão em [AppRoutes.tsx](frontend/src/routes/AppRoutes.tsx). Por exemplo:

- `/login` mostra o login;
- `/cadastro` mostra o cadastro;
- `/denunciar` mostra a página de denúncia;
- `/admin/denuncias` mostra a administração das denúncias.

### Leaflet

Leaflet é usado para mostrar o mapa em [DenunciarPage.tsx](frontend/src/pages/DenunciarPage.tsx). Ao clicar no mapa, o usuário seleciona latitude e longitude.

O projeto usa os mapas visuais do OpenStreetMap como camada do Leaflet.

### SMTP por e-mail

O backend pode enviar e-mails usando `smtplib` em [email_service.py](Backend/app/services/email_service.py).

Ele usa as informações presentes no `.env`, como servidor SMTP, porta, usuário e senha.

### LocalStorage

LocalStorage é uma área do navegador usada para guardar pequenas informações mesmo depois de recarregar a página.

Neste projeto ele guarda:

- o token JWT;
- os dados básicos da sessão;
- em algumas áreas, uma cópia local de denúncias.

É importante entender que o LocalStorage não substitui o banco de dados.

## 3. Organização das pastas e arquivos

### Estrutura geral

```text
GuardiaoVerde/
├── Backend/
│   ├── alembic/
│   ├── app/
│   │   ├── core/
│   │   ├── models/
│   │   ├── routers/
│   │   ├── schemas/
│   │   ├── services/
│   │   ├── database.py
│   │   └── main.py
│   ├── uploads/
│   ├── .env.example
│   ├── requirements.txt
│   └── alembic.ini
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── components/
│   │   ├── contexts/
│   │   ├── data/
│   │   ├── pages/
│   │   ├── routes/
│   │   ├── services/
│   │   ├── App.tsx
│   │   ├── main.tsx
│   │   └── styles.css
│   ├── package.json
│   └── vite.config.ts
├── README.md
└── DOCUMENTACAO_ARQUIVOS.md
```

As pastas `node_modules`, ambientes virtuais Python e arquivos gerados não precisam ser estudados para entender a lógica. Eles contêm dependências ou resultados de execução.

### Configurações importantes

#### Backend/.env.example

Define o formato das variáveis necessárias ao backend:

- `DATABASE_URL`: endereço do banco;
- `SECRET_KEY`: chave usada para assinar tokens JWT;
- `SMTP_*`: dados para envio de e-mail.

A senha real não deve ficar exposta em arquivos compartilhados.

#### Backend/requirements.txt

Lista as bibliotecas Python que o backend usa. É a dependência principal do ambiente Python.

#### frontend/package.json

Lista bibliotecas JavaScript e os comandos disponíveis no frontend.

#### frontend/vite.config.ts

Configura o Vite e ativa o plugin React.

### Backend: arquivos importantes

#### Backend/app/main.py

Responsável por iniciar a API.

Dentro dele:

- cria o aplicativo FastAPI;
- configura CORS, ou seja, quais sites podem chamar a API;
- define a pasta de uploads;
- chama `ensure_default_admin()`;
- registra os routers de autenticação, usuários, denúncias e notícias;
- possui a rota raiz `/`.

O CORS permite que o frontend em `localhost:5173` use o backend em `localhost:8000`.

A função `ensure_default_admin` cria o administrador padrão caso ele ainda não exista.

#### Backend/app/database.py

Responsável pela conexão com o banco.

- lê `DATABASE_URL` do `.env`;
- cria o mecanismo de conexão;
- cria `SessionLocal`, que abre sessões com o banco;
- cria `Base`, usada pelas classes de modelo;
- fornece `get_db()` para entregar uma sessão às rotas.

Quando uma rota recebe `db: Session = Depends(get_db)`, ela está pedindo uma sessão de banco temporária.

#### Backend/app/models/models.py

Define as classes correspondentes às tabelas do banco.

Principais classes:

- `Usuario`;
- `Denuncia`;
- `HistoricoDenuncia`;
- `Foto`;
- `Noticia`;
- `Comentario`;
- `Curtida`;
- `ONG`.

#### Backend/app/core/security.py

Centraliza as regras de segurança:

- transforma senha em hash;
- confere senha;
- cria token JWT;
- lê e valida o token;
- identifica o usuário atual;
- verifica se o usuário está ativo;
- verifica se é administrador;
- verifica se é o administrador principal;
- desfaz bloqueios temporários quando o prazo termina.

#### Backend/app/core/dependencies.py

Arquivo de reexportação das funções de segurança mais usadas pelas rotas.

#### Backend/app/routers/auth.py

Contém as rotas de login e verificação do token.

Principais funções:

- `login_para_obter_token` valida usuário e senha e cria o token;
- `verificar_token` confirma que o token recebido continua válido.

#### Backend/app/routers/usuarios.py

Contém o maior conjunto de operações relacionadas ao usuário:

- cadastro;
- perfil;
- alteração de dados;
- foto;
- senha;
- exclusão da própria conta;
- listagem para administradores;
- bloqueio ou ativação;
- criação de administrador secundário;
- exclusão de administrador secundário;
- verificação de e-mail por código.

#### Backend/app/routers/denuncias.py

Arquivo central do fluxo de denúncias.

Principais funções:

- `validar_status_denuncia`: aceita somente os status previstos;
- `serializar_historico`: transforma histórico em dados enviados ao frontend;
- `serializar_denuncia`: transforma uma denúncia em dados enviados ao frontend;
- `listar_denuncias`: lista todas as denúncias;
- `listar_minhas_denuncias`: filtra pelo usuário autenticado;
- `criar_denuncia`: cria uma denúncia e seu histórico inicial;
- `alterar_status_denuncia`: altera status e cria novo histórico;
- funções de solicitação e confirmação de verificação de e-mail.

#### Backend/app/routers/noticias.py

Controla o feed de notícias:

- listar notícias;
- obter uma notícia;
- criar notícia;
- curtir ou remover curtida;
- comentar.

Somente administradores podem criar notícias.

#### Backend/app/services/email_service.py

Envia e-mails usando SMTP.

Funções principais:

- `send_email`: faz a conexão com o servidor de e-mail;
- `send_report_status_email`: avisa sobre mudança no status da denúncia;
- `send_email_verification_email`: envia código ou link de verificação.

O envio só acontece se as configurações SMTP estiverem disponíveis.

#### Backend/app/schemas

Contém os formatos Pydantic usados pelo backend:

- `usuario.py`: cadastro, perfil, senha e status;
- `token.py`: resposta do login;
- `noticia.py`: criação e leitura de notícias e comentários.

### Frontend: arquivos importantes

#### frontend/src/main.tsx

É o ponto de entrada do React.

Ele:

- encontra o elemento `root` no HTML;
- cria a aplicação React;
- envolve o sistema em `AuthProvider`;
- permite que o contexto de autenticação seja usado por todas as telas.

#### frontend/src/App.tsx

Define o componente principal e aplica `CssBaseline`, que limpa estilos padrão do navegador.

#### frontend/src/routes/AppRoutes.tsx

Lista todas as páginas e seus caminhos no navegador.

É importante distinguir:

- rotas públicas: `/login` e `/cadastro`;
- rotas privadas: `/dashboard`, `/perfil`, `/denunciar`, `/ongs` e notícias;
- rotas administrativas: `/admin`, `/admin/denuncias` e `/admin/relatorios`.

#### frontend/src/routes/PrivateRoute.tsx

Protege a navegação no frontend.

Se não houver sessão, manda o usuário para `/login`. Se a rota exige administrador e o usuário não for administrador, manda para `/dashboard`.

Essa proteção melhora a experiência da interface, mas o backend continua sendo a proteção real das ações.

#### frontend/src/contexts/AuthContext.tsx

Guarda o estado de autenticação.

Ele usa `token` e `user` no `localStorage` e oferece:

- `login`;
- `logout`;
- `updateUser`;
- `signed`;
- `isAdmin`;
- `isAdminPrincipal`.

#### frontend/src/services/api.ts

É o cliente central da API.

Além de configurar o endereço base e anexar o token, ele exporta funções usadas por várias páginas, como:

- `getCurrentUser`;
- `updateProfile`;
- `getDenuncias`;
- `getMinhasDenuncias`;
- `createDenuncia`;
- `updateDenunciaStatus`;
- `getUsers`;
- `updateUserStatus`.

#### frontend/src/services/noticias.ts

Agrupa as chamadas específicas do módulo de notícias:

- buscar lista;
- buscar uma notícia;
- criar notícia;
- curtir;
- comentar.

#### frontend/src/data/denuncias.ts

Define os tipos TypeScript usados pelas denúncias e manipula o armazenamento local `guardiaverde_denuncias`.

Também contém:

- `statusLabels`: nomes exibidos na tela;
- `criaHistorico`: cria um objeto de histórico local;
- `getStoredDenuncias`: lê denúncias do navegador;
- `persistDenuncias`: salva denúncias no navegador.

Isso é uma parte de dados locais e não representa automaticamente o banco principal.

#### frontend/src/pages/Login.tsx

Realiza o login.

O componente:

1. recebe e-mail e senha;
2. envia os dados para `/auth/login`;
3. recebe o token;
4. chama `/usuarios/me` para obter os dados do usuário;
5. guarda token e usuário no contexto;
6. envia o usuário para `/dashboard`.

#### frontend/src/pages/Cadastro.tsx

Envia nome, username, e-mail e senha para `POST /usuarios/`.

Se o cadastro der certo, apresenta um alerta e leva o usuário ao login.

#### frontend/src/pages/DenunciarPage.tsx

É a tela principal do fluxo de denúncia no frontend.

Ela permite informar:

- título;
- descrição;
- categoria;
- gravidade;
- cidade;
- estado;
- data da ocorrência;
- coordenadas no mapa;
- fotos.

As fotos escolhidas são convertidas em `DataURL` dentro do navegador apenas para visualização local. Não existe uma rota atual nesta página que envie esses dados para uma tabela de fotos no backend.

No estado atual, o envio da denúncia nesta página cria o objeto no frontend e o salva no LocalStorage. A página não chama `createDenuncia` da API no momento em que confirma o envio.

#### frontend/src/pages/AdminDenunciasPage.tsx

Página administrativa das denúncias.

Ela:

- tenta buscar denúncias em `GET /denuncias/`;
- usa LocalStorage como fallback em caso de erro;
- permite pesquisar por texto;
- permite filtrar por status;
- chama `POST /denuncias/{id}/status` ao mudar o status;
- atualiza a interface e o histórico local;
- impede transições fora da sequência definida na interface.

A sequência definida no frontend é:

```text
pendente -> aceita -> em_andamento -> resolvida
pendente -> recusada
```

#### frontend/src/pages/Perfil.tsx

Gerencia o perfil do usuário:

- carrega dados em `/usuarios/me`;
- altera nome, username e e-mail;
- envia foto;
- altera senha;
- solicita código de verificação;
- confirma o código;
- pode excluir a conta.

#### frontend/src/pages/FeedNoticias.tsx

Busca notícias do backend e permite:

- visualizar o feed;
- criar notícia, se o usuário for administrador;
- curtir ou retirar a curtida.

#### frontend/src/pages/NoticiaPage.tsx

Abre uma notícia específica e permite ler comentários, curtir e publicar novo comentário.

#### frontend/src/pages/AdminPanel.tsx

Mostra todos os usuários e permite ações administrativas:

- pesquisar;
- filtrar;
- bloquear;
- ativar;
- tornar inativo;
- cadastrar administrador secundário;
- excluir administrador secundário.

Algumas ações ficam disponíveis somente para o administrador principal.

#### frontend/src/pages/AdminReportsPage.tsx

Calcula números apresentados ao administrador, como:

- total de denúncias;
- denúncias por status;
- total de usuários;
- usuários ativos, inativos e bloqueados;
- quantidade de administradores.

As informações são buscadas das APIs de denúncias e usuários. Em caso de erro, parte da tela pode usar dados locais já presentes no navegador.

#### frontend/src/pages/OngsPage.tsx

Apresenta uma lista fixa de ONGs ambientais armazenada diretamente no componente frontend.

Não é necessário confundir essa página com a tabela `ONG` do banco. No estado atual do código, os cards exibidos vêm do array definido em `OngsPage.tsx`, não de uma consulta ao backend.

#### frontend/src/pages/Dashboard.tsx

É o painel principal após o login.

Ele:

- atualiza os dados do usuário atual;
- mostra o nome e a foto;
- mostra o menu;
- permite ir para denúncia, perfil, ONGs e área administrativa;
- apresenta o feed de notícias.

## 4. Explicação das principais funções e responsabilidades

### `get_password_hash` e `verify_password`

Estão em [security.py](Backend/app/core/security.py).

- `get_password_hash` recebe a senha digitada e cria um hash;
- `verify_password` compara uma senha digitada com o hash salvo;
- o sistema usa esse mecanismo no cadastro e no login.

### `create_access_token`

Recebe os dados do usuário e uma duração de expiração.

Ele cria um JWT e usa `SECRET_KEY` para garantir que o token não possa ser alterado facilmente.

### `get_current_active_user`

É uma dependência usada pelas rotas protegidas.

Ela:

1. recebe o token;
2. decodifica o token;
3. procura o usuário no banco;
4. atualiza bloqueios vencidos;
5. rejeita contas inativas ou bloqueadas;
6. devolve o usuário autenticado.

### `get_current_admin_user`

Recebe o usuário ativo e verifica se seu tipo é `administrador`.

### `get_current_primary_admin_user`

Verifica se o administrador é o administrador principal, antes de permitir ações exclusivas como criar ou excluir outros administradores.

### `authenticate_user`

Recebe o banco, o e-mail ou ID digitado e a senha.

Ela procura o usuário e compara a senha usando Argon2. Se estiver tudo certo, pode devolver o usuário.

### `criar_usuario`

Está em [usuarios.py](Backend/app/routers/usuarios.py).

Ela recebe `UsuarioCreate`, normaliza o e-mail e o username, verifica duplicidade e cria o usuário no banco com tipo `usuario` e status `ativo`.

### `login_para_obter_token`

Está em [auth.py](Backend/app/routers/auth.py).

Ela recebe o formulário de login, chama `authenticate_user` e cria o token JWT.

### `criar_denuncia`

Está em [denuncias.py](Backend/app/routers/denuncias.py).

Ela recebe um objeto com dados da denúncia, identifica o usuário autenticado e:

- exige título e descrição;
- define categoria padrão caso não seja informada;
- define gravidade padrão;
- registra status `pendente`;
- salva a denúncia;
- cria o histórico inicial;
- salva o histórico;
- devolve a denúncia criada.

### `alterar_status_denuncia`

Está em [denuncias.py](Backend/app/routers/denuncias.py).

Ela somente aceita usuário administrador. Recebe ID da denúncia, novo status e observação.

Depois:

- confirma que a denúncia existe;
- valida o novo status;
- cria o registro de histórico;
- altera o campo `status` da denúncia;
- salva no banco;
- agenda o e-mail caso o usuário tenha e-mail verificado;
- devolve uma mensagem de sucesso.

### `serializar_denuncia`

Converte o objeto SQLAlchemy em um objeto comum com campos que o frontend consegue receber em JSON.

O JSON é um formato de texto usado para trocar dados entre frontend e backend.

### `serializar_noticia`

Conta curtidas e comentários e monta os dados enviados ao frontend pela API de notícias.

### `curtir_noticia`

Procura se o usuário já curtiu determinada notícia.

- se já curtiu, remove a curtida;
- se ainda não curtiu, cria a curtida;
- calcula o novo total;
- devolve o resultado.

## 5. Principais fluxos do sistema

### Fluxo de acesso ao sistema

1. O usuário abre `/login`.
2. Digita e-mail e senha.
3. [Login.tsx](frontend/src/pages/Login.tsx) envia uma requisição para `/auth/login`.
4. [auth.py](Backend/app/routers/auth.py) recebe os dados.
5. [security.py](Backend/app/core/security.py) procura o usuário e confere a senha.
6. O backend devolve um token JWT.
7. O frontend busca os dados em `/usuarios/me`.
8. O usuário e o token são guardados no `AuthContext` e no LocalStorage.
9. O usuário é redirecionado para `/dashboard`.

### Fluxo de cadastro

1. O usuário abre `/cadastro`.
2. Preenche nome, username, e-mail e senha.
3. [Cadastro.tsx](frontend/src/pages/Cadastro.tsx) envia os dados para `POST /usuarios/`.
4. [usuarios.py](Backend/app/routers/usuarios.py) recebe os dados.
5. O backend verifica e-mail e username duplicados.
6. A senha é transformada em hash por [security.py](Backend/app/core/security.py).
7. O novo usuário é criado com status ativo e tipo usuário.
8. O registro é confirmado no banco.
9. O frontend retorna o usuário para `/login`.

### Fluxo de login

1. O backend recebe e-mail e senha.
2. O sistema procura o usuário no banco.
3. A senha digitada é comparada ao hash salvo.
4. Se existir, o token é criado.
5. Se estiver inativo ou bloqueado, o backend rejeita o login.
6. O frontend guarda o token e busca o perfil.

### Fluxo de denúncia pelo backend

Esta é a versão confirmada nas rotas da API:

1. Um usuário autenticado chama `POST /denuncias/`.
2. [denuncias.py](Backend/app/routers/denuncias.py) recebe os dados.
3. `get_current_active_user` confirma que o usuário existe e está ativo.
4. O backend valida título e descrição.
5. A classe `Denuncia` recebe os dados.
6. A sessão SQLAlchemy adiciona a denúncia.
7. `db.commit()` grava a denúncia no banco.
8. O sistema cria um `HistoricoDenuncia` inicial.
9. O histórico registra:
   - status anterior: `pendente`;
   - novo status: `pendente`;
   - observação informando que foi encaminhada ao administrador.
10. O frontend ou cliente recebe a denúncia criada em JSON.

### Situação atual da página de denúncia no frontend

É importante distinguir o que o backend aceita do que a tela realmente faz agora.

Na página [DenunciarPage.tsx](frontend/src/pages/DenunciarPage.tsx):

1. o usuário clica em `Denunciar`;
2. aparece o formulário;
3. o usuário informa os dados;
4. pode abrir o mapa do Leaflet;
5. pode selecionar fotos;
6. confirma o envio;
7. o componente cria o objeto `Denuncia` no frontend;
8. o objeto recebe `id_usuario: 999` e o status `pendente`;
9. o objeto é salvo em `localStorage` pela chave `guardiaverde_denuncias`;
10. uma mensagem aparece na tela.

Neste momento, essa página não chama `createDenuncia` e não envia o formulário para `POST /denuncias/`.

Portanto, uma denúncia criada pela tela atual pode aparecer localmente no navegador, mas não é automaticamente criada na tabela `denuncia` do backend.

O administrador tenta primeiro buscar dados reais com `GET /denuncias/`. Se conseguir, mostra os dados da API. O arquivo local continua sendo usado como armazenamento/fallback em partes da interface.

### Fluxo administrativo de alteração de status

1. O administrador entra em `/admin/denuncias`.
2. [AdminDenunciasPage.tsx](frontend/src/pages/AdminDenunciasPage.tsx) tenta buscar as denúncias da API.
3. Cada denúncia é exibida como cartão.
4. O administrador escolhe aceitar, colocar em andamento, concluir ou recusar.
5. A interface pede uma observação.
6. `updateDenunciaStatus` envia `POST /denuncias/{id}/status` com status e observação.
7. [denuncias.py](Backend/app/routers/denuncias.py) verifica se o usuário é administrador.
8. O backend valida o novo status.
9. Um `HistoricoDenuncia` é criado.
10. O status da denúncia é alterado no banco.
11. Se o usuário tiver e-mail verificado, o backend agenda o envio do e-mail.
12. A tela também atualiza seu estado local.

### Histórico da denúncia

Toda mudança registrada pela API inclui:

- denúncia relacionada;
- usuário dono da denúncia;
- status anterior;
- novo status;
- observação;
- nome e username do administrador;
- data da alteração.

Na criação inicial, o histórico é criado com status anterior e novo status iguais a `pendente`.

Observe que o modelo possui `HistoricoDenuncia`, mas na implementação atual `Denuncia` não declarou uma relação SQLAlchemy chamada `historico`. Como `serializar_denuncia` verifica essa relação com `hasattr`, o histórico pode aparecer vazio nas respostas da API enquanto não houver essa relação definida. Esse é um ponto que pode ser observado ou corrigido em uma manutenção futura.

### Fluxo de perfil

1. [Perfil.tsx](frontend/src/pages/Perfil.tsx) chama `GET /usuarios/me`.
2. O backend identifica o usuário pelo JWT.
3. Os dados são exibidos nos campos.
4. Ao atualizar dados, o frontend chama `PUT /usuarios/me`.
5. O backend valida os dados e atualiza o usuário.
6. Quando há foto, o frontend envia `FormData` para `PUT /usuarios/me/foto`.
7. O backend salva o arquivo em `Backend/uploads/profiles`.
8. O novo caminho da foto é devolvido e guardado no contexto.

### Fluxo de alteração de senha

1. O usuário informa senha atual e nova senha.
2. O frontend envia `PUT /usuarios/me/senha`.
3. O backend confere a senha atual.
4. Gera o novo hash Argon2.
5. Atualiza `senha_hash` no banco.

### Fluxo de bloqueio de usuário

1. O administrador entra no painel.
2. Escolhe ativo, inativo ou banido.
3. Para banimento, pode escolher 30 dias, 90 dias ou permanente.
4. O frontend envia `PUT /usuarios/{id}/status`.
5. O backend atualiza `status` e `bloqueado_ate`.
6. A próxima requisição do usuário verifica o bloqueio.
7. Quando o prazo termina, `atualizar_status_bloqueio_automatico` volta o status para ativo.

### Fluxo de notícias

1. O usuário autenticado abre o dashboard.
2. [FeedNoticias.tsx](frontend/src/pages/FeedNoticias.tsx) chama `GET /noticias/`.
3. [noticias.py](Backend/app/routers/noticias.py) consulta apenas notícias com status `publicada`.
4. O backend calcula total de curtidas e comentários.
5. Também identifica se o usuário atual já curtiu cada notícia.
6. O frontend mostra o feed.

Para criar uma notícia:

1. um administrador clica em adicionar notícia;
2. informa título, conteúdo e opção de imagem;
3. o frontend chama `POST /noticias/`;
4. o backend verifica se o usuário é administrador;
5. cria o registro com o autor atual;
6. devolve a nova notícia.

### Fluxo de curtida

1. O usuário clica no ícone de coração.
2. [NoticiaPage.tsx](frontend/src/pages/NoticiaPage.tsx) ou `FeedNoticias.tsx` chama `POST /noticias/{id}/curtir`.
3. O backend procura uma curtida desse usuário nessa notícia.
4. Se encontrar, remove; caso contrário, cria.
5. Conta o total atualizado.
6. O frontend mostra o novo resultado.

### Fluxo de comentário

1. O usuário escreve o comentário.
2. O frontend chama `POST /noticias/{id}/comentarios`.
3. O backend verifica se o texto não está vazio e se a notícia existe.
4. Cria o comentário com o usuário atual e a data.
5. Atualiza a leitura da notícia.
6. O frontend mostra o comentário novamente.

## 6. Banco de dados

### Como o banco é configurado

[database.py](Backend/app/database.py) lê `DATABASE_URL` e cria o engine SQLAlchemy.

[env.py](Backend/alembic/env.py) usa a mesma variável para executar migrações.

O projeto possui migrações em [Backend/alembic/versions](Backend/alembic/versions), incluindo:

- schema inicial;
- `bloqueado_ate`;
- `email_verificado`;
- campos de autoria e username.

### Principais tabelas

#### `usuario`

Guarda:

- ID;
- nome;
- username;
- e-mail;
- hash da senha;
- foto;
- tipo de usuário;
- administrador principal;
- status;
- prazo de bloqueio;
- verificação de e-mail;
- data de cadastro.

Relacionamentos:

- possui denúncias;
- possui notícias;
- pode fazer comentários;
- pode fazer curtidas;
- pode cadastrar ONGs.

#### `denuncia`

Guarda:

- usuário responsável;
- título;
- descrição;
- categoria;
- localização;
- cidade;
- estado;
- latitude;
- longitude;
- data da ocorrência;
- gravidade;
- status;
- data de registro.

#### `historico_denuncia`

Guarda cada alteração registrada da denúncia:

- denúncia;
- usuário dono da denúncia;
- status anterior;
- novo status;
- observação;
- nome e username do administrador;
- data da alteração.

#### `foto`

Guarda dados de fotos relacionadas a denúncias, como URL, data e descrição.

No frontend atual, a seleção de fotos da denúncia não está sendo enviada para uma tabela de fotos.

#### `noticia`

Guarda:

- autor;
- título;
- conteúdo;
- imagem;
- data;
- status;
- nome e username do autor.

#### `comentario`

Guarda:

- usuário;
- notícia;
- texto;
- data;
- status;
- nome e username do autor.

#### `curtida`

Relaciona uma notícia com o usuário que a curtiu e registra a data.

Não há uma restrição única explícita no modelo mostrado, mas a lógica da rota verifica se já existe e evita uma nova ocorrência para o mesmo usuário e notícia.

#### `ong`

Guarda dados de uma ONG cadastrada:

- usuário que cadastrou;
- nome;
- descrição;
- área de atuação;
- site;
- doação;
- redes sociais;
- status;
- data.

A página frontend `OngsPage` usa uma lista fixa e não consulta essa tabela no estado atual.

### Como o código usa o banco

As operações básicas são:

- `db.query(Modelo)` consulta dados;
- `db.add(objeto)` prepara um novo registro;
- `db.commit()` confirma alterações;
- `db.refresh(objeto)` atualiza o objeto com dados gerados pelo banco;
- `db.delete(objeto)` marca remoção;
- `db.rollback()` desfaz uma transação em caso de erro.

## 7. Comunicação entre as partes do sistema

### Frontend

O frontend é responsável pela aparência e pela interação.

Ele usa:

- React para componentes;
- React Router para páginas;
- Axios para chamadas HTTP;
- AuthContext para usuário logado;
- LocalStorage para token e dados temporários;
- Material UI para interface;
- Leaflet para mapa.

### Backend

O backend recebe requisições e aplica regras.

Ele usa:

- FastAPI para rotas;
- Pydantic para formatos;
- SQLAlchemy para banco;
- JWT para autenticação;
- SMTP para e-mails.

### Banco de dados

O banco guarda dados permanentes.

O SQLAlchemy traduz classes Python em tabelas e registros.

### Caminho completo de uma chamada

Um exemplo real de alteração de status é:

```text
Administrador clica em Concluir
        ↓
AdminDenunciasPage monta novo status e observação
        ↓
updateDenunciaStatus usa Axios
        ↓
POST /denuncias/{id}/status
        ↓
FastAPI executa alterar_status_denuncia
        ↓
get_current_admin_user confirma privilégio
        ↓
SQLAlchemy atualiza Denuncia
        ↓
SQLAlchemy cria HistoricoDenuncia
        ↓
Banco PostgreSQL salva as mudanças
        ↓
Backend devolve mensagem de sucesso
        ↓
Frontend atualiza o estado na tela
```

### Caminho completo do login

```text
Login preenchido no navegador
        ↓
POST /auth/login
        ↓
authenticate_user confere usuário e senha
        ↓
create_access_token cria JWT
        ↓
Frontend guarda token no LocalStorage
        ↓
getCurrentUser busca /usuarios/me
        ↓
AuthContext identifica usuário e papel
        ↓
PrivateRoute permite ou bloqueia páginas
```

## 8. Resumo do funcionamento geral

Ao iniciar o projeto:

```text
main.py inicia a API
        ↓
ensure_default_admin verifica o administrador padrão
        ↓
Routers disponibilizam rotas
        ↓
Frontend inicia no Vite
        ↓
Usuário faz login ou cadastro
        ↓
Backend valida o token em ações protegidas
        ↓
Usuário vê dashboard e notícias
        ↓
Usuário pode criar denúncia na interface
        ↓
Estado atual: tela salva a denúncia no LocalStorage
        ↓
Backend possui uma API completa para persistir denúncia no banco
        ↓
Administrador busca e altera denúncias
        ↓
Backend registra o histórico e pode enviar e-mail
```

As duas fontes de dados de denúncia merecem atenção: o frontend possui dados locais e a API possui dados persistentes. Para estudar ou evoluir o projeto, a principal ação será confirmar qual parte da aplicação deve ser a fonte oficial e integrar o formulário corretamente à API.

## 9. Glossário de termos

### API

Conjunto de rotas que permite que programas conversem entre si.

Neste projeto, o frontend conversa com o backend por meio da API.

### Backend

Parte que contém regras e acesso ao banco.

### Frontend

Parte visual que o usuário usa no navegador.

### Componente

Bloco da interface criado com React.

Exemplo: `Login`, `Dashboard` e `DenunciarPage` são componentes.

### Estado

Dados que podem mudar na interface durante o uso.

React usa `useState` para guardar esses dados.

### Contexto

Forma de compartilhar dados entre vários componentes sem passar manualmente todos os dados de tela em tela.

O `AuthContext` guarda os dados da sessão.

### Hook

Função especial do React usada para trabalhar com recursos como estado, efeitos e contextos.

Exemplos: `useState`, `useEffect`, `useContext`, `useMemo` e `useCallback`.

### Rota

Caminho da aplicação ou da API.

Exemplo: `/denunciar` é uma rota do frontend e `/denuncias/` é uma rota do backend.

### Dependência

Neste contexto FastAPI, é uma função fornecida automaticamente a outra função.

Exemplo: `Depends(get_db)` entrega uma sessão do banco.

### Middleware

Código executado antes ou depois de uma requisição. O CORS do [main.py](Backend/app/main.py) é configurado como middleware.

### ORM

Biblioteca que transforma tabelas em objetos da linguagem de programação.

SQLAlchemy funciona como ORM neste projeto.

### Modelo

Classe que representa uma tabela ou estrutura de dados.

Exemplo: `Usuario`, `Denuncia` e `Noticia` são modelos SQLAlchemy.

### Schema

Formato de dados esperado ou devolvido pela API.

Exemplo: `UsuarioCreate` informa quais dados o cadastro precisa receber.

### JWT

Token usado para identificar o usuário em requisições autenticadas.

### LocalStorage

Área de armazenamento dentro do navegador.

### JSON

Formato usado para enviar dados entre frontend e backend.

### Hash

Resultado de um processo de proteção usado para não guardar a senha diretamente.

### Migração

Alteração registrada no banco de dados para criar ou modificar tabelas.

### Endpoint

Uma rota específica da API que executa uma ação.

Exemplo: `POST /denuncias/` é um endpoint.

### Transação

Conjunto de mudanças no banco que são confirmadas juntas por `commit`.

### BackgroundTask

Tarefa executada em segundo plano pelo FastAPI.

Neste projeto, é usada para agendar envio de e-mail após determinadas ações.

## 10. O que devo estudar para entender melhor o projeto

### 1. HTML e CSS

Importância:

- entender o conteúdo da página;
- compreender componentes visuais;
- estudar estilos em [styles.css](frontend/src/styles.css).

### 2. JavaScript moderno

Estude:

- funções;
- objetos;
- arrays;
- promessas;
- `async` e `await`;
- `map`, `filter`, `find` e `reduce`.

Esses conceitos aparecem em praticamente todas as páginas React.

### 3. TypeScript básico

Estude:

- tipos;
- interfaces;
- tipos opcionais;
- tipos literais;
- funções tipadas.

Depois compare com [denuncias.ts](frontend/src/data/denuncias.ts).

### 4. React básico

Estude:

- componentes;
- propriedades;
- estado;
- eventos;
- renderização;
- formulários.

Comece pelas páginas mais simples:

- [Login.tsx](frontend/src/pages/Login.tsx);
- [Cadastro.tsx](frontend/src/pages/Cadastro.tsx);
- [OngsPage.tsx](frontend/src/pages/OngsPage.tsx).

### 5. React Router

Estude:

- `BrowserRouter`;
- `Routes`;
- `Route`;
- `Navigate`;
- `Outlet`;
- `useNavigate`;
- `useParams`.

Depois leia [AppRoutes.tsx](frontend/src/routes/AppRoutes.tsx) e [PrivateRoute.tsx](frontend/src/routes/PrivateRoute.tsx).

### 6. Axios e HTTP

Estude:

- métodos GET, POST, PUT e DELETE;
- status HTTP;
- cabeçalhos;
- JSON;
- erros de resposta.

Depois leia [api.ts](frontend/src/services/api.ts).

### 7. Python básico

Estude:

- classes;
- funções;
- listas e dicionários;
- exceções;
- módulos e imports;
- tipos opcionais.

### 8. FastAPI

Estude:

- criação da aplicação;
- decorators como `@router.get` e `@router.post`;
- parâmetros de rota;
- query parameters;
- respostas HTTP;
- dependências.

### 9. Pydantic

Estude a diferença entre recebimento de dados e validação. Leia os arquivos em [Backend/app/schemas](Backend/app/schemas).

### 10. SQL e bancos relacionais

Estude:

- tabelas;
- primary key;
- foreign key;
- consultas;
- joins;
- commits;
- transações.

Depois relacione com [models.py](Backend/app/models/models.py).

### 11. SQLAlchemy

Estude:

- `declarative_base`;
- `Column`;
- `ForeignKey`;
- `Session`;
- `query`;
- `commit` e `refresh`.

### 12. JWT e autenticação

Estude:

- login;
- hash de senha;
- token;
- expiração;
- autorização por perfil.

Depois leia [security.py](Backend/app/core/security.py) e [auth.py](Backend/app/routers/auth.py).

### 13. Alembic

Estude o uso das migrações para criar tabelas e evoluir o banco sem perder o histórico das alterações.

### 14. Ordem sugerida para estudar o código

Uma sequência prática é:

1. [main.tsx](frontend/src/main.tsx);
2. [AppRoutes.tsx](frontend/src/routes/AppRoutes.tsx);
3. [AuthContext.tsx](frontend/src/contexts/AuthContext.tsx);
4. [Login.tsx](frontend/src/pages/Login.tsx);
5. [api.ts](frontend/src/services/api.ts);
6. [main.py](Backend/app/main.py);
7. [auth.py](Backend/app/routers/auth.py);
8. [security.py](Backend/app/core/security.py);
9. [models.py](Backend/app/models/models.py);
10. [denuncias.py](Backend/app/routers/denuncias.py);
11. [DenunciarPage.tsx](frontend/src/pages/DenunciarPage.tsx);
12. [AdminDenunciasPage.tsx](frontend/src/pages/AdminDenunciasPage.tsx);
13. [noticias.py](Backend/app/routers/noticias.py);
14. [usuarios.py](Backend/app/routers/usuarios.py).

## Observações importantes identificadas no código

Estas diferenças ajudam a entender o projeto como ele está agora:

- o backend possui rotas completas para denúncias;
- a página atual `DenunciarPage` salva no LocalStorage e não chama `POST /denuncias/`;
- `AdminDenunciasPage` tenta buscar dados da API e usa LocalStorage como fallback;
- a página de ONGs usa uma lista fixa no frontend;
- o usuário administrador padrão é criado ao iniciar o backend;
- o histórico existe no banco, mas a relação com a denúncia não está definida no modelo atual;
- e-mails dependem da configuração SMTP e da verificação do e-mail do usuário;
- o backend possui CORS apenas para portas locais específicas do frontend;
- `SECRET_KEY` possui um fallback padrão no código e deve ser configurado por variável de ambiente em uso real.

Essas observações não mudam o propósito do projeto. Elas mostram exatamente quais partes estão completas, quais estão integradas e quais ainda precisam de alinhamento para que frontend e backend tenham uma única fonte de dados.
