# AI Dividend Investor — v0.1

Painel local de simulação para carteira de ETFs/ações americanas com foco em dividendos.

## O que esta versão faz
- Dashboard Streamlit acessível pelo navegador.
- Registra aporte mensal em BRL e converte para USD usando câmbio informado manualmente.
- Simula compras fracionadas com preços demonstrativos.
- Aplica limite por ordem e nunca usa alavancagem.
- Mantém caixa de dividendos separado do custo das posições.
- Guarda ordens e posições em SQLite.
- Inclui conector opcional para consultar conta e enviar ordens **somente PAPER** na Alpaca.

## O que NÃO faz
- Não usa cotações reais na simulação local.
- Não prevê dividendos nem simula pagamentos automaticamente.
- Não conecta a uma conta live.
- Não constitui recomendação de investimento.

## Instalação
Requer Python 3.10+.

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Abra o endereço local mostrado no terminal. Para acessar pelo celular, computador e celular precisam estar na mesma rede Wi-Fi; execute `streamlit run app.py --server.address 0.0.0.0` e use o IP local do computador. Não exponha essa porta diretamente à internet.

## Como testar
1. Abra o painel.
2. Informe aporte BRL, câmbio e custo estimado.
3. Clique em **Registrar aporte simulado**.
4. Clique em **Executar ciclo automático de simulação**.
5. Confira posições e ordens.

Os preços em `src/strategy.py` são deliberadamente fictícios. Troque-os por dados verificados antes de qualquer avaliação de estratégia.

## Alpaca Paper (opcional, fase posterior)
1. Crie uma conta Paper Only em https://app.alpaca.markets/signup.
2. Gere chaves da conta Paper.
3. Copie `.env.example` para `.env` e preencha apenas as chaves PAPER.
4. Instale dependências e teste primeiro a leitura de conta pelo `paper_account_status()` em `broker_alpaca_paper.py`.

O módulo de corretora não é chamado pelo painel e não executa ordens automaticamente. Antes de ligar qualquer ordem PAPER, faça revisão do código e valide o ativo em `GET /v2/assets`, incluindo `tradable`, `fractionable` e exchange.

## Limites atuais
- O ciclo local escolhe o primeiro ETF da lista para demonstrar o fluxo; não avalia yield real.
- Ordem simulada limitada ao caixa e ao limite configurado no painel.
- O conector PAPER limita cada ordem a US$ 10.
- Não há endpoint live no código.

## Próximas melhorias
1. Cotações históricas e atuais com fonte licenciada.
2. Calendário e histórico real de dividendos.
3. Simulador de dividendos com datas ex-dividendo e pagamento.
4. Backtest com custos, spread e câmbio.
5. Regras de seleção aprovadas pelo usuário.
6. Autenticação e hospedagem protegida para acesso remoto.
7. Só depois, revisão jurídica/fiscal e implementação live separada.
