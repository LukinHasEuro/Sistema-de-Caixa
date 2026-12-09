# Sistema de Caixa - Big Big Lanches

Sistema de autoatendimento e gestão de pedidos desenvolvido para a **Feira do Empreendedorismo do CAEGW**, para a empresa fictícia **Big Big Lanches**.

O cliente monta o pedido em um totem, paga por Pix ou cartão, e o pedido aparece em tempo real na cozinha e no telão. A administração acompanha tudo por um painel próprio e por uma planilha de vendas.

---

## Funcionalidades

### Totem (cliente)
- Cardápio com preços e ingredientes.
- Personalização de itens: o cliente pode retirar ingredientes e o preço total é descontado automaticamente.
- Nome no pedido, com filtro de nomes proibidos (baseado em regex).
- Travas de segurança: o pedido não pode ser feito sem ingredientes (mínimo de 2 por item).
- Modo Kiosk (artificial) para uso em tela dedicada.
- Pagamento via Pix (QR Code) ou cartão (método manual).
- Página de pagamento finalizado adaptada para mobile.
- Proteção anti-duplicação de pedidos.

### Cozinha
- Painel com os pedidos recebidos, nome do cliente e método de pagamento (Dinheiro, Pix ou Cartão).
- Impressão ou exportação em PDF das vias do cliente e da cozinha.

### Telão
- Painel público para acompanhamento dos pedidos.
- Não exige login.

### Administração
- Página de login (totem e administração; o telão fica de fora).
- Painel administrativo estilizado.
- Counter de vendas: limite de unidades vendidas para cada item do cardápio.
- Varredura de dispositivos na rede local, com página própria na administração.

### Relatórios
- Planilha de vendas com backup automático, contendo valor total, método de pagamento e quantidade por produto.

---

## Estrutura

> Ajuste conforme a estrutura real do repositório.

```
Sistema-de-Caixa/
├── cozinha.py        # Rotas e lógica do painel da cozinha
├── iniciar.bat       # Script de inicialização (Windows)
├── templates/        # Páginas HTML (totem, pix, cozinha, telão, admin)
├── static/           # CSS, JS e imagens
└── ...
```

---

## Como executar

1. Clone o repositório:
   ```bash
   git clone https://github.com/LukinHasEuro/Sistema-de-Caixa.git
   cd Sistema-de-Caixa
   ```

2. Instale as dependências:
   ```bash
   pip install -r requirements.txt
   ```

3. Inicie o sistema:
   - No Windows, execute o `iniciar.bat`.
   - Ou rode manualmente o arquivo principal do servidor (ex.: `python app.py`).

4. Acesse pelo navegador:
   - Totem: `http://localhost:<porta>/`
   - Cozinha: `http://localhost:<porta>/cozinha`
   - Telão: `http://localhost:<porta>/telao`
   - Administração: `http://localhost:<porta>/admin`

> Substitua `<porta>` e as rotas pelos valores reais do projeto. Os demais dispositivos (totem, cozinha, telão) acessam pelo IP do computador servidor na rede local.

---

## Segurança

- Totem e administração exigem login.
- Defina sua própria senha antes de usar em produção e não versione credenciais reais.

---

## Tecnologias

- Back-end: Python
- Front-end: HTML, CSS e JavaScript
- Banco de dados: SQL
- Relatórios: planilha de vendas com backup
- Pagamentos: Pix (QR Code) e cartão manual

---

## Contexto

Projeto criado para a Feira do Empreendedorismo do CAEGW. A Big Big Lanches é uma empresa fictícia, criada apenas para fins educacionais e de demonstração.

---

## Autor

Desenvolvido por [LukinHasEuro](https://github.com/LukinHasEuro).
