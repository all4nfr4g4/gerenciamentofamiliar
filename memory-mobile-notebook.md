# Integração Mobile/Notebook

## Acesso pelo Navegador (Recomendado)

### Streamlit Sharing/Community
- **URL**: `https://seu-usuario.streamlit.app`
- **Como acessar**:
  1. Qualquer navegador (celular, notebook, tablet)
  2. Basta abrir a URL
  3. Dados são sincronizados via GitHub

### Vantagens
- ✅ Não precisa instalar nada
- ✅ Funciona em qualquer dispositivo com navegador
- ✅ Dados sincronizados automaticamente
- ✅ Interface touch-friendly no mobile

### Desvantagens
- ⬇️ Necessita de internet
- ⬇️ Limitações do Streamlit Free Tier
- ⬇️ Interface não é "nativa" de app

---

## Acesso Local (Alternativa)

### Executando Localmente
```bash
streamlit run app.py
```
- Acessar em `http://localhost:8501`
- Compartilhar IP da rede local: `http://192.168.1.x:8501`
- **Para celular**: Conectar no mesmo Wi-Fi e usar o IP local

### Vantagens
- ✅ Funciona sem internet (após carregado)
- ✅ Interface completa
- ✅ Sem limitações de free tier

### Desvantagens
- ⬇️ Precisa instalar Python/Streamlit
- ⬇️ IP fixo necessário na rede local
- ⬇️ Dados locais apenas (não sincronizam automaticamente)
- ⬇️ Requer reinicialização se mudar de rede

---

## Sincronização de Dados entre Dispositivos

### Cenário 1: Apenas Streamlit Cloud
- Todos acessam `https://seu-app.streamlit.app`
- Qualquer edição salva em `data/family_finance.json` no GitHub
- **Resultado**: Todos veem as mesmas mudanças imediatamente

### Cenário 2: Local + Cloud (Híbrido)
- Um dispositivo executa localmente `streamlit run app.py`
- Outros acessam o deploy na nuvem
- **Cuidado**: Pode haver conflitos se ambos modificarem dados simultaneamente

### Cenário 3: Todos Locais na mesma rede
- Executar em um notebook/PC central
- Outros acessam via IP local: `http://192.168.1.100:8501`
- **Sincronização**: Manual - exportar/importar JSON via botão "Importar Dados"

---

## Recomendação para o Caso de Uso

### Recomendado: Streamlit Cloud apenas
1. Deploy no streamlit.io usando GitHub repo
2. Ambos (você e esposa) acessam pela URL no navegador de cada dispositivo
3. Usar o botão "Importar Dados" se precisar restaurar algo
4. Usar o botão "Limpar Todos os Dados" com cuidado

### Alternativa Híbrida
1. Deploy na nuvem para acesso remoto
2. Um dos dois executa localmente como backup
3. Sincronizar manualmente a cada mudança importante exportando JSON

### Evitar: Apenas local sem cloud
- Dados isolados em cada dispositivo
- Difícil manter sincronização
- Risco de perder dados
