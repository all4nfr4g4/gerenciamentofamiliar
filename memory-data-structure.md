# Estrutura de Dados Familiar

## Schema Atual (data/family_finance.json)

```json
{
  "meses": [],
  "lancamentos": [],  // [{data, categoria, descricao, valor, tipo}]
  "budgets": {},      // {categoria: valor_orcado}
  "escola_modulos": [], // [{nome, mensalidade, inicio, fim, pago}]
  "carro": {
    "seguro_mensal": 0.0,
    "combustivel_mensal": 0.0,
    "manutencao_mensal": 0.0,
    "ultima_manutencao": null,
    "prox_manutencao": null
  },
  "subs": {
    "streaming": [],   // [{nome, preco, ativo, data_inicio}]
    "apps": []        // [{nome, preco, ativo, data_inicio}]
  }
}
```

## Chaves Importantes para Sincronização

### `lancamentos` - Mais provável de ser editado frequentemente
- Cada lançamento tem: data, categoria, descricao, valor, tipo
- Deve ser o foco principal do controle

### `budgets` - Orçamentos por categoria
- Essencial para comparação despesa vs orçamento
- Deve ser persistido entre sessões

### `carro` - Dados do veículo
- Valores mensais fixos
- Datas de manutenção
- Menos frequente de ser alterado

### `escola_modulos` - Custos educacionais
- Múltiplos módulos/cursos
- Mensalidades e períodos
- Controle de pagamento

### `subs` - Subscrições
- Streaming e apps
- Preços mensais
- Controle de ativo/Inativo

## Estratégia de Versionamento

1. **Commit inicial**: Estrutura atual do app.py + data/family_finance.json
2. **Cada sessão**: Dados salvos automaticamente via `save_data()` 
3. **Push manual ou automático**: Via GitHub Actions ou interface web
4. **Conflitos**: Resolvidos quando ambos editaram mesmo lançamento

## Migração Futura

Se precisar adicionar novos campos:
- Adicionar com `DEFAULT_DATA` fallback
- Manter compatibilidade verso abaixo
- Documentar mudanças no MEMORY.md
