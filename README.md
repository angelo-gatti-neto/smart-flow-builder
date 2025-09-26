# Meu Smart Flow - Protótipo Funcional

## 📖 Sobre o Projeto

Este projeto é um protótipo funcional inspirado no produto "Smart Flow" da empresa ColmeIA. O objetivo é demonstrar a arquitetura e os conceitos de um sistema de orquestração de fluxos de chatbot, onde usuários de negócio podem criar, editar e gerenciar conversas de forma visual, sem a necessidade de programação.

O sistema foi desenvolvido como uma prova de conceito para um processo seletivo, focando nas habilidades de desenvolvimento backend, integração de APIs (simulada através da manipulação de arquivos JSON) e construção de uma aplicação web interativa.

---

## ✨ Funcionalidades Principais

- **Painel de Controle (`/admin`):** Interface para visualizar todos os fluxos de conversa existentes.
- **Criação de Fluxos:** Permite criar novos fluxos de conversa a partir do zero.
- **Edição Visual de Fluxos (`/admin/editor`):** Uma interface baseada em formulários para adicionar, editar e remover os passos de uma conversa, definindo a lógica e o texto do bot.
- **Persistência de Dados:** Os fluxos são salvos como arquivos `.json` no servidor, simulando um banco de dados de documentos.
- **Chat Dinâmico (`/chat`):** Uma interface de chat que permite ao usuário final escolher e interagir com qualquer um dos fluxos criados no painel de controle.

---

## 🛠️ Tecnologias Utilizadas

- **Backend:**
  - **Python 3**
  - **FastAPI:** Framework web para a construção da API REST.
  - **Uvicorn:** Servidor ASGI para rodar a aplicação.
- **Frontend:**
  - **HTML5**
  - **CSS3**
  - **JavaScript (Vanilla):** Para a interatividade do editor e da página de chat.
- **Renderização de Templates:**
  - **Jinja2:** Para integrar a lógica do backend com as páginas HTML.

---

## 🚀 Como Executar o Projeto

1.  **Clone o repositório (ou baixe os arquivos):**
    ```bash
    git clone [URL_DO_SEU_REPOSITORIO_NO_GITHUB]
    ```

2.  **Navegue até a pasta do projeto:**
    ```bash
    cd meu-smart-flow
    ```

3.  **Crie um ambiente virtual (recomendado):**
    ```bash
    python -m venv venv
    source venv/bin/activate  # No Windows: venv\Scripts\activate
    ```

4.  **Instale as dependências:**
    ```bash
    pip install -r requirements.txt
    ```

5.  **Inicie o servidor:**
    ```bash
    uvicorn app:app --reload
    ```

6.  **Acesse a aplicação no seu navegador:**
    - Painel de Controle: `http://127.0.0.1:8000/admin`
    - Chat: `http://127.0.0.1:8000/chat`