@AGENTS.md

# Projeto de estudo: placar de truco (Next.js + SQL Server + Socket.io)

Objetivo: eu aprender Next.js, não só ter o app pronto. Trabalho na Prosistemas com Next.js + SQL Server + socket, então este projeto treina a mesma stack num domínio simples.

## Regras para o Claude

- Responda em português.
- Passo a passo, como no trabalho: um passo por vez. O Claude diz o que fazer e por quê, eu faço e aviso quando terminei, e só então vem o próximo passo.
- Antes de escrever código, explique o conceito em poucas linhas e onde ele roda (servidor ou cliente).
- Escreva no máximo um arquivo por vez e me deixe implementar partes simples.
- Código simples, nível júnior, sem padrões avançados.
- Ao final de cada fase, me faça 3 perguntas para checar se eu entendi.
- Se eu fizer algo errado, aponte o erro e me deixe corrigir antes de mostrar a solução.

## Stack

- Next.js 16 (App Router, TypeScript, Tailwind, Turbopack), sem pasta `src/`.
- SQL Server rodando no Docker, acessado com o pacote `mssql` e SQL escrito à mão (queries parametrizadas). Sem ORM.
- Socket.io com servidor customizado (`server.js`) para o placar em tempo real.
- 3D: modelos feitos no Blender 5.2 por scripts Python em `blender/`, exportados como `.glb` com compressão Draco para `public/models/`. No site, three.js + `@react-three/fiber` + `@react-three/drei`.
- No final vira PWA para instalar no celular. Deploy em Render ou Railway (a Vercel não roda servidor customizado com socket).

## Quem faz o quê

- Next.js, banco e socket: eu escrevo, o Claude explica e revisa (regras acima).
- 3D (scripts do Blender e componentes three.js): o Claude faz. Mesmo assim, ele me explica a parte que é do Next: por que o 3D é `"use client"`, por que carrega com import dinâmico, onde ele entra na página.

Diferenças do Next 16 que importam aqui:
- `params` e `searchParams` são Promise: `const { codigo } = await params`.
- `middleware.ts` foi renomeado para `proxy.ts`.

## Fases

| Fase | O que construir | Conceito do Next |
|------|-----------------|------------------|
| 0 | Desenhar as telas no Figma (cores, componentes, telas) | Planejar antes de codar |
| 1 | Telas estáticas: home, criar mesa, placar, histórico | App Router, layout, page, rota dinâmica `[codigo]` |
| 2 | Listar o histórico de partidas | Server Components buscando dados direto do banco |
| 3 | Criar a mesa e marcar ponto | Server Actions e Route Handlers (`app/api/.../route.ts`) |
| 4 | Tabelas no SQL Server | Driver `mssql`, queries parametrizadas, `.env` |
| 5 | Placar sincronizado | Socket.io com `server.js` customizado |
| 6 | Login simples e ranking | `proxy.ts`, cookies, `"use client"` vs server |
| 7 | Outros jogos (buraco, UNO, placar livre...) | Refatorar para uma config por jogo, tipos no TypeScript |

Fase atual: 1 (telas estáticas seguindo o Figma). A fase 0 (Figma) foi aprovada em 09/12/2026. O 3D entra no site depois que as telas da fase 1 existirem, começando pela home.

Primeiro só o truco. Os outros jogos só na fase 7, mas o banco já tem a coluna `jogo` para não precisar migrar depois.

## Como o app é usado (decidido em 09/12/2026)

- Um celular só, em cima da mesa. Uma pessoa marca os pontos dos dois times. Ninguém precisa entrar numa mesa nem ter conta para jogar contra você. Entrar com código existe, mas é opcional (ver "Compartilhar a mesa" abaixo).
- Os nomes dos times (Nós/Eles) podem ser trocados na Nova partida e no meio do jogo (engrenagem no placar → Ajustes da partida).
- As regras são configuráveis: "Partida até" (12, 14...), quanto vale a mão, a escada do truco (3, 6, 9, 12) e se tem mão de onze / mão de ferro. A mão especial acompanha o alvo: partida até 14 tem "mão de 13". Presets: Paulista (até 12, mão de 11), Mineiro (como o Lucas joga: mão vale 1, truco vale 3, partida até 14, mão de 13; falta confirmar se depois do truco tem seis, nove e doze) e Do meu jeito.
- Modo mesa: opção que vira o painel de Eles 180°, para o time da frente ler o placar.
- Vários jogos: a Home mostra Truco, Buraco, UNO e Placar livre. Só o truco existe por enquanto; os outros entram na fase 7.
- Nome do app: **Tento**.
- Compartilhar a mesa é opcional (fase 5, com socket). Normalmente só uma pessoa marca. Quem criou a mesa pode compartilhar de dois jeitos: o **código** deixa o adversário entrar e marcar junto, e o **link** é só para ver o placar ao vivo (modo telão, numa TV ou em outro celular). Nenhum dos dois pede conta. Por isso a coluna `codigo` continua na tabela `mesas`.

## Regras do truco (variante paulista)

- Duas duplas (ou dois jogadores). O jogo vai até 12 pontos.
- Cada mão vale 1 ponto.
- Truco: a mão passa a valer 3. Quem recebe pode aceitar, correr ou aumentar para seis (6), depois nove (9), depois doze (12).
- Se um time corre, o outro ganha o valor anterior ao pedido: correu do truco = 1, do seis = 3, do nove = 6, do doze = 9.
- Por isso o placar só soma 1, 3, 6, 9 ou 12 por mão.
- Mão de onze: quando um time chega a 11 e o outro não, o time que tem 11 olha as cartas do parceiro e decide se joga. Se jogar, a mão vale 3. Se correr, o adversário ganha 1. Na mão de onze ninguém pede truco.
- Mão de ferro (11 a 11): todos jogam com as cartas viradas para baixo e quem ganhar a mão ganha o jogo.
- Ganha quem chegar a 12 ou mais primeiro (ex.: 10 + truco de 3 = vitória).

## Modelagem do banco

O placar não fica num campo `pontos_total`. Cada ponto marcado vira uma linha na tabela `pontos`, e o total é um `SUM`. Desfazer o último ponto é apagar a última linha.

```sql
CREATE TABLE mesas (
  id INT IDENTITY PRIMARY KEY,
  codigo VARCHAR(6) NOT NULL UNIQUE,
  jogo VARCHAR(30) NOT NULL DEFAULT 'truco-paulista',
  tento VARCHAR(20) NOT NULL DEFAULT 'feijao', -- feijao | milho | palito
  status VARCHAR(20) NOT NULL DEFAULT 'jogando', -- jogando | finalizada
  criada_em DATETIME2 NOT NULL DEFAULT SYSDATETIME(),
  finalizada_em DATETIME2 NULL
);

CREATE TABLE times (
  id INT IDENTITY PRIMARY KEY,
  mesa_id INT NOT NULL REFERENCES mesas(id),
  nome VARCHAR(50) NOT NULL
);

CREATE TABLE pontos (
  id INT IDENTITY PRIMARY KEY,
  mesa_id INT NOT NULL REFERENCES mesas(id),
  time_id INT NOT NULL REFERENCES times(id),
  valor INT NOT NULL, -- truco: 1, 3, 6, 9, 12 (outros jogos podem ter qualquer valor, até negativo)
  criado_em DATETIME2 NOT NULL DEFAULT SYSDATETIME()
);
```

## UI e responsividade

O app é usado no celular, em cima da mesa. Pensar mobile primeiro, sempre.

- Botões grandes (no mínimo 56px de altura), números enormes, pouca coisa na tela.
- Tela cheia com `100dvh` (não `100vh`, que quebra no celular por causa da barra do navegador).
- Respeitar o notch: `viewportFit: 'cover'` no `export const viewport` do layout + `env(safe-area-inset-*)` no CSS.
- `touch-action: manipulation` nos botões (sem zoom no toque duplo).
- Funcionar em pé e deitado.
- Manter a tela acesa durante a partida (Wake Lock API).
- Testar no celular de verdade: o `npm run dev` mostra um endereço "Network" (ex.: `http://192.168.1.17:3001`) que abre no celular ligado no mesmo Wi-Fi.

## Figma (fase 0)

O Claude monta o arquivo inteiro no Figma: design system, telas e protótipo, com acabamento de app profissional. Depois do protótipo aprovado, as telas são feitas no código seguindo o Figma.

- Criar um arquivo NOVO na pasta do time do plano estudante, não nos rascunhos: https://www.figma.com/files/team/1684267332020491253/folder/658924040 (`planKey` = `team::1684267332020491253`, `projectId` = `658924040`).
- Nunca abrir, editar ou apagar os outros arquivos que já estão nessa pasta.
- Ordem: primeiro a Home e o Placar, para eu aprovar a direção visual vendo a tela. Só depois o resto.
- Páginas: Capa, Fundamentos (cores, tipografia, espaçamento, raios), Componentes, Telas, Protótipo.
- Variáveis de cor com os mesmos nomes que vão para o `globals.css` (`--color-ouro` etc.):

| Nome | Cor | Onde usa |
|---|---|---|
| `fundo` | `#0B0F0C` | Fundo do app |
| `feltro` | `#12301F` | Mesa e cartões |
| `texto` | `#F3EAD7` | Textos |
| `apagado` | `#9A9384` | Textos secundários |
| `ouro` | `#D4A443` | Ação principal e destaques |
| `vermelho` | `#C2352B` | Truco e mão de onze |

- Telas: Home (escolha do jogo), Nova partida, Placar (normal, truco pedido, mão de onze, mão de ferro, vitória, modo mesa), Ajustes da partida, Histórico. Celular primeiro (larguras 360 e 393), placar também deitado. Tema escuro (modo Noite) e claro (modo Dia).
- Tentos: quem cria a mesa escolhe o tento (feijão, milho ou palito de fósforo) na tela Nova mesa, e dá para trocar no placar. Cada time tem uma fileira de 12 tentos que vai enchendo com os pontos.
- Placar: tocar no painel do time marca o ponto. O botão TRUCO! sobe o valor da mão (3 → 6 → 9 → 12) e o próximo toque num time marca esse valor. Embaixo: trocar tento, TRUCO! e desfazer. Mão de onze e mão de ferro aparecem como aviso vermelho (sem truco). Vitória abre uma tela de fim de jogo com "Nova partida" e "Desfazer".
- Fontes: Fraunces (números grandes e títulos) e Geist (interface).

## Direção visual: "boteco à meia-noite"

Mesa de feltro verde no escuro, uma lâmpada de boteco iluminando o centro. As 4 manilhas são cartas pretas com relevo dourado (o zap já existe: `blender/zap.py`, prévia em `blender/zap-preview.png`).

Momentos 3D planejados:
- Home: as 4 manilhas flutuando, reagindo ao inclinar o celular (giroscópio).
- TRUCO!: o zap bate na tela, a tela treme e o celular vibra. Seis, nove e doze vão ficando mais fortes (a luz esquenta até o vermelho).
- Tentos: cada ponto cai como grão de feijão/palito no lado do time, como no truco de verdade.
- Mão de onze: luz vermelha pulsando. Mão de ferro: a lâmpada apaga e só se veem as cartas viradas.
- Vitória: chuva de cartas.

Regras do 3D no celular:
- O 3D é uma camada de enfeite. O placar (HTML normal) tem que funcionar sem ele.
- Carregar o 3D só no navegador, depois da página (import dinâmico).
- Cada modelo `.glb` com menos de 200 KB. Limitar a resolução (`dpr` no máximo 2).
- Pausar a animação quando a aba estiver escondida.
- Com `prefers-reduced-motion`, sem tremer e sem animação forte.
