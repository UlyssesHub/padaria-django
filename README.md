# Padaria Pão e Lar — site em Django

Site de pedidos online para uma padaria, desenvolvido com **Python e Django** como projeto
da disciplina (IESB — Desenvolvimento de aplicação Web utilizando Django).

A diretora Maria precisava resolver dois problemas: **filas longas** no balcão e clientes que
**precisavam ir até a padaria** para comprar. O site resolve isso assim:

| Problema | Solução no site |
|---|---|
| Filas longas no balcão | Pedido online com **retirada agendada** de 30 em 30 minutos. Cada horário aceita no máximo 8 pedidos, então a equipe prepara tudo antes e o cliente retira no **Balcão Expresso** só informando o código. |
| Cliente precisa ir até a padaria | **Entrega em domicílio** (grátis acima de R$ 60) e cardápio online com preço e disponibilidade do dia. |
| Desperdício e custo de produção | **Painel da padaria** com a lista de produção do dia (quanto de cada produto foi reservado). |
| Qualidade e credibilidade do pão | **Avaliações** dos clientes (1 a 5 estrelas) e formulário **Fale conosco**, acompanhados pela diretora no painel administrativo. |

![Página inicial](docs/prints/home.jpg)

## Funcionalidades

- Cardápio com filtro por categoria e busca que ignora acentos (`pao` encontra "pão")
- Página de cada produto com ingredientes, alergênicos e avaliações
- Carrinho de compras guardado na sessão (funciona sem login)
- Cadastro, login e "Minha conta" (telefone e endereço salvos para o próximo pedido)
- Finalização do pedido: retirada ou entrega, escolha de horário com vagas, pagamento na retirada/entrega
- Acompanhamento do pedido com barra de progresso (Recebido → Em preparo → Pronto → Retirado/Entregue)
- Painel da padaria (somente equipe): quadro de pedidos do dia, botões para avançar o status e lista de produção
- Painel administrativo do Django personalizado (preços, disponibilidade, pedidos, avaliações e mensagens)
- Layout responsivo (computador e celular)
- 35 testes automatizados

## Tecnologias

Python 3.10+ · Django 5.2 (LTS) · SQLite · HTML5 · CSS3 · JavaScript (sem frameworks) · Pillow

## Como executar

```bash
# 1. Baixar o projeto
git clone https://github.com/UlyssesHub/padaria-django.git
cd padaria-django

# 2. Criar e ativar o ambiente virtual
python -m venv venv
venv\Scripts\activate          # Windows
source venv/bin/activate       # Linux / macOS

# 3. Instalar as dependências
pip install -r requirements.txt

# 4. Criar o banco de dados e cadastrar os dados de demonstração
python manage.py migrate
python manage.py popular_padaria

# 5. Iniciar o servidor
python manage.py runserver
```

Acesse **http://127.0.0.1:8000/**

### Usuários de demonstração

| Perfil | Usuário | Senha |
|---|---|---|
| Diretora (equipe e admin) | `maria` | `padaria2026` |
| Clientes | `ana`, `joao`, `carla`, `rafael` | `cliente2026` |

- Painel da padaria: http://127.0.0.1:8000/painel/
- Administração: http://127.0.0.1:8000/admin/

> As senhas acima são apenas para demonstração local.

## Testes

```bash
python manage.py test
```

## Estrutura

```
padaria-django/
├── padaria/     configurações do projeto (settings.py, urls.py)
├── core/        página inicial e "Fale conosco"
├── catalogo/    categorias, produtos, avaliações e o comando popular_padaria
├── carrinho/    carrinho de compras na sessão
├── pedidos/     pedidos, agendamento de horários e painel da padaria
├── contas/      cadastro, login e perfil do cliente
├── templates/   layout base e partes reutilizáveis
└── static/      CSS, JavaScript, fontes e ícones
```

As regras de negócio (horários, capacidade por horário, taxa de entrega etc.) ficam em
`PADARIA`, no final de `padaria/settings.py`.

## Telas

| Cardápio | Agendamento sem fila |
|---|---|
| ![Cardápio](docs/prints/cardapio.jpg) | ![Horários](docs/prints/horarios.jpg) |

| Painel da padaria | Acompanhamento do pedido |
|---|---|
| ![Painel](docs/prints/painel.jpg) | ![Pedido](docs/prints/pedido.jpg) |

---
Projeto acadêmico. As ilustrações dos produtos foram desenhadas em SVG para este projeto.
Fontes Fraunces e DM Sans sob a licença SIL Open Font License (ver `static/fonts`).
