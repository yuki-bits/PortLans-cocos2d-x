# 06 — Hooks, HUD e cena

## Por que hookar

O `.so` do jogo é fechado para você (você não recompila). Mas ele chama
funções da própria engine (cocos2d-x) e você conhece os símbolos. Você pode
interpor:

- **substituir** o ponteiro na reloc/GOT (se o seu loader resolve) ou
- **patchar** o prologo / usar um trampolim simples.

No caso de referência, o loader resolve símbolos e consegue redirecionar
chamadas para wrappers que logam e/ou alteram comportamento.

## Ocultar botões virtuais da HUD

Objetivo: esconder o D-pad/tiro virtual desenhado pelo jogo (você já tem
controle físico), sem quebrar a lógica.

O que funcionou:
- hookar `CCNode::setOpacity` / `draw` e forçar opacidade 0 para nós marcados;
- marcar nós pelo nome do sprite/frame no momento da criação
  (`CCSprite::initWithSpriteFrameName`, etc.);
- manter uma lista de nomes-alvo (ex.: `Button_L.png`, `go_right.png`);
- **não** usar `setVisible(false)` se o jogo usa visibilidade para lógica;
  preferir opacidade 0 + draw skip controlado.

## Achar o botão real (não chute coordenada)

Para "apertar" o botão de arma/reload/pausa do jeito que o jogo entende,
leia a posição real do nó na árvore:

- pegue a instância da HUD (`UIBoard::instance()`/singleton) pelo símbolo;
- leia os vetores/ponteiros de botões (offsets confirmados por disassembly
  do `.so` no Ghidra/objdump);
- converta para coordenada de tela (anchor/posição/size do nó).

Isso é frágil entre versões do jogo, então **confira offsets** no `.so` que
você tem.

## Recarregar arma — exemplo de "chame a lógica real"

Erro comum: mandar um tap numa coordenada fixa e "às vezes funciona".

Caminho robusto (descoberto por disassembly):
- `WeaponItemButton::select()` no botão já selecionado chama `onBuyBullet()`;
- então, ao apertar Select/X/Y, encontre o botão selecionado e chame
  `select()` diretamente pelo símbolo mangled.

```c
// conceito
void (*weapon_select)(void*) = dlsym_game("_ZN16WeaponItemButton6selectEv");
weapon_select(btn_selecionado);
```

Confirme o símbolo com `nm -D`/`objdump -T` no seu `.so`.

## Detectar a cena de batalha

Para modo automático Cursor/Fase, localize o ponteiro global da cena atual
(ex.: `g_pBattleScene` no BSS) somando `load_base + offset_bss` (offset visto
no binário). Quando deixa de ser NULL → entrou em batalha.

## Z-order / "sprite em cima"

cocos2d-x 2.x desenha por `zOrder` (e ordem de inserção no mesmo z). Se algo
aparece por cima errado:
- logue a árvore: para cada filho do nó de campo, imprima classe (por vptr),
  zOrder, posição;
- compare z do jogador e dos inimigos;
- correção segura: só subir o z do jogador quando um inimigo estiver >= z
  dele (nunca baixar inimigos, nunca mexer em efeitos/sangue).

Próximo: [07 — Empacotamento](07-empacotamento.md).
