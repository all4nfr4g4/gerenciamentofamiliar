# Gerenciamento Familiar Financeiro

Aplicativo Streamlit para controle financeiro familiar, projetado para ser acessado tanto no notebook quanto no celular via navegador.

## 🌐 Deploy na Nuvem

Este aplicativo pode ser deployado gratuitamente no [Streamlit Community Cloud](https://share.streamlit.io/).

### Passos para Deploy:

1. **Crie um repositório no GitHub** com estes arquivos:
   - `app.py`
   - `data/family_finance.json`
   - `.gitignore`
   - `README.md`

2. **Conecte ao Streamlit Cloud**:
   - Acesse [share.streamlit.io](https://share.streamlit.io)
   - Faça login com sua conta GitHub
   - Clique em "New app"
   - Selecione o repositório criado
   - Main file path: `app.py`

3. **Acesse de qualquer dispositivo**:
   - URL: `https://seu-usuario.streamlit.app`
   - Funciona em celular, notebook, tablet

### Sincronização de Dados

- Todos os dados são salvos em `data/family_finance.json`
- As alterações são salvas automaticamente no GitHub
- Ambos os usuários (você e esposa) podem editar pelo navegador
- Use "Importar Dados" ou "Limpar Todos os Dados" nas Configurações se necessário

## 📱 Como Usar

### Páginas Disponíveis:

1. **Visão Geral** - Saldo, receitas, despesas e gráficos resumo
2. **Lançamentos** - Adicionar e visualizar transações diárias
3. **Orçamento Mensal** - Definir metas por categoria e comparar com gasto real
4. **Despesas do Carro** - Controle de seguro, combustível e manutenção
5. **Despesas da Casa** - Condomínio, IPTU, água, luz
6. **Escola/Crínica** - Módulos, mensalidades e custos educacionais
7. **Subscrições e Planos** - Streaming e aplicativos
8. **Relatórios e Gráficos** - Análises detalhadas e fluxo de caixa
9. **Configurações** - Importar, limpar dados e ver estatísticas

### Formatação Monetária

- Valores são exibidos em Real Brasileiro (R$)
- Formato: `R$ 1.234,56`
- Função `fmtBR()` converte números para formato brasileiro

## 👥 Para Você e sua Esposa

### Acessando:
1. Abra o navegador em qualquer dispositivo (celular, notebook)
2. Acesse a URL do deploy Streamlit
3. Login não é necessário - o app é aberto

### Sincronização:
- Qualquer lançamento ou alteração é salva imediatamente
- Ambos verão as atualizações na próxima vez que abrirem o app
- Use a página de Configurações para importar/limpar se houver necessidade

### Dicas:
- Registre lançamentos diariamente para melhor controle
- Defina orçamentos reais nas categorias mais gastas
- Use o comparativo mês a mês para identificar tendências

## 🛠️ Tecnologia

- **Frontend**: Streamlit
- **Gráficos**: Plotly (interativos)
- **Dados**: JSON persistente no GitHub
- **Backend**: Python 3.x

## 📄 Licença

Este projeto está sob a licença MIT. Sinta-se livre para usar e modificar.
