# Deploy Streamlit com Sincronização de Dados

## Objetivo
Transformar o app.py local em um deploy na nuvem (Streamlit Sharing/Community) com sincronização de dados via GitHub, para ser acessível tanto no celular quanto no notebook.

## Estratégia Atual

### 1. Dados no GitHub
- O arquivo `data/family_finance.json` deve ser commitado no repositório
- Cada usuário tem sua própria cópia (fork ou branch)
- O Streamlit Community Edition lê o repositório diretamente

### 2. Fluxo de Sincronização
- **Edição via web**: Ambos podem editar pelo interface do Streamlit no navegador
- **Commit automático**: O Streamlit salva automaticamente de volta no repositório
- **Conflitos**: Resolver via Git como de costume

### 3. Deploy Options

#### Opção A: Streamlit Community Cloud (Mais Simples)
- Conectar repositório GitHub ao streamlit.io
- Definir `streamlit run app.py` como entrypoint
- Dados persistem no mesmo repositório
- **Vantagem**: Zero custo, configurado em minutos
- **Desvantagem**: Requer internet, mudanças são via interface web ou push Git

#### Opção B: Render/Free Tier
- Container Docker com Streamlit
- Mais controle, mas requer Dockerfile
- **Vantagem**: Mais flexível, custom domains
- **Desvantagem**: Configuração mais complexa

#### Opção C: VPS/Heroku
- Máximo controle, custo envolvido
- **Vantagem**: Personalizado
- **Desvantagem**: Custo mensal, manutenção

## Próximos Passos

1. **Criar repositório GitHub** (se não existir)
2. **Fazer push dos arquivos atuais**
3. **Configurar Streamlit Community Cloud**
4. **Testar acesso mobile via navegador**

## Considerações de Segurança
- Dados financeiros serão públicos do repositório
- Considerar .gitignore para secrets se houver no futuro
- Cada usuário deve ter acesso de escrita ao repositório
