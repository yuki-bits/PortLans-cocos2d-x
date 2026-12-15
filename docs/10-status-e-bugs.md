# 10 — Status e bugs abertos (onde paramos)

Este documento é a parte mais importante para quem quiser continuar.
Ele descreve **o que já funciona**, **o que foi tentado** e **o que ainda
está quebrado / em investigação** no port de referência.

> Sem nomes de jogo. O caso de referência é um jogo cocos2d-x 2.x (ARM64,
> Android), rodando num RG35XX Plus / R36S com Knulli/ArkOS.

## O que já funciona

- [x] Loader carrega `libgnustl_shared.so` + `libgame.so` (AArch64), aplica
      relocations; `--check` reporta **0 unresolved imports**.
- [x] **28/28 símbolos JNI** exportados e resolvidos.
- [x] JNIEnv/JavaVM fake mínimos (strings, classes, métodos comuns).
- [x] Shims Bionic→glibc (pthread mutex/cond com tamanhos Bionic, `sem_t`,
      `jmp_buf`, locale, propriedades Android, logcat).
- [x] SDL2 + EGL/GLES2 (Mali) inicializa; `nativeInit(640,480)` e loop
      `nativeRender` rodam.
- [x] Áudio via SDL2_mixer (música/efeitos do jogo tocam).
- [x] Menu abre, navegação por cursor virtual funciona.
- [x] Controles na fase: D-pad anda, A/B atira (hold), L1 troca arma,
      L2/R2 usam habilidade/robô (quando equipados), Start pausa.
- [x] Detecção automática de cena de batalha (`g_pBattleScene` BSS) para
      alternar Cursor ↔ Fase; diálogos forçam cursor temporariamente.
- [x] Toque multi-id (move/fire/reload/HUD separados) — permite andar e
      atirar ao mesmo tempo.
- [x] Ocultação de botões virtuais da HUD por hook (opacidade 0 / draw
      skip), sem `setVisible(false)`.
- [x] Coordenadas da HUD lidas da árvore real (`UIBoard`), não fixas.

## Onde paramos

O port está **jogável em grande parte**, mas faltam confirmações no console
real para dois bugs reportados pelo teste em hardware.

### Bug A — Recarga/compra de munição (Select/X/Y)

**Sintoma reportado:** Select não recarregava a arma.

**Causa provável (confirmada por disassembly):** o loader mandava um tap num
pixel fixo (ex.: `475,415`), que não batia com o botão real do layout.

**Correção implementada (no código do loader, build de referência):**
- resolver `WeaponItemButton::select()` pelo símbolo mangled;
- localizar o vetor real de `WeaponItemButton` dentro do `UIBoard`
  (offsets confirmados no `.so`);
- achar o botão com flag "selecionado" (`+328 != 0`) e chamar `select()`
  diretamente. Quando o botão já está selecionado, `select()` cai em
  `onBuyBullet()` — exatamente o caminho do toque real.
- fallback: toque duplo no item 0; último recurso: tap em coordenada
  configurável por env.
- o log passa a mostrar `reload: WeaponItemButton::select(N) direct call (ammo X -> Y)`.

**Status:** corrigido no código; **aguardando confirmação no console** (ver
se `ammo` sobe no log e no jogo). Se `X -> X`, o jogo recusou a compra (sem
dinheiro) — não é bug do input.

### Bug B — Sprite de zumbi aparecendo "em cima" do personagem

**Sintoma reportado:** alguns sprites de zumbi renderizam quase em cima do
personagem. Relato adicional (a confirmar): pode acontecer mais durante o
carregamento / primeiros momentos.

**O que o disassembly mostra (hipótese enfraquecida):**
- o campo adiciona o parallax em `z=-2`, o soldado em `z=2` e os zumbis em
  `z=0`;
- cocos2d-x 2.x mantém filhos ordenados por `zOrder` ao inserir.
- portanto, pela lógica do jogo, o soldado deveria desenhar por último.

**Correção/mitigação implementada:**
- rede de segurança automática (`ez_enforce_soldier_top`): a cada ~0,5 s,
  percorre os filhos do `BattleField` (CCArray, layout conhecido) e, se algum
  nó `Zombie` tiver `z >= z do soldado`, sobe o soldado para `maior_z + 1`.
  Nunca abaixa nada; não mexe em efeitos/sangue (`other`). Desligável por env.
- diagnóstico `EZ_WORLD_DEBUG=1`: loga a cada 1,5 s a ordem real de pintura
  (`child[i] kind z pos d=(dx,dy)`), o `z` do soldado, o tamanho do campo e a
  posição do corpo do zumbi. Compara vptr com `_ZTV* + 16` (ABI Itanium real).

**Status:** mitigação no código; **causa raiz não confirmada**. Precisa de
log do console com `EZ_WORLD_DEBUG=1`.

**Hipóteses em aberto (o que o log vai distinguir):**
1. **z-order real invertido** (zumbi `z >= soldier z`) → a rede de segurança
   deve corrigir e o log mostrará `soldier z raised ...`.
2. **posição/spawn** (zumbi realmente colado; `d` pequeno) → não é z-order;
   investigar `generateZombiePosition` / tamanho do campo (`battlefield size`
   pequeno indica layout/carregamento errado).
3. **parte do sprite / animação** (corpo/cabeça/sombra desalinhada) → z-order
   correto, bug visual de frame/offset; precisa identificar qual zumbi/parte.
4. **efeito/sangue** (`other`) desenhado acima → não é zumbi; log mostra.
5. **sintoma só durante carregamento** → pode ser atlas/textura ainda não
   pronta ou estado transitório; testar `EZ_NO_TEX_UNLOAD=1` / observar o
   momento.

## O que precisamos de quem testar

Envie `log.txt`/`ezloader.log` com:

```
EZ_WORLD_DEBUG=1
EZ_TOUCH_DEBUG=1
```

E descreva:
- qual inimigo (tipo/cor) e o que aparece por cima (corpo inteiro, cabeça,
  braço, sombra, sangue);
- se acontece o tempo todo ou só nos primeiros segundos/carregamento;
- se a munição sobe ao apertar Select/X/Y (e o que o log mostra).

## Bugs/limitações conhecidos (menores)

- Warnings de `-Wformat-truncation` no log (cosmético).
- Caminhos de áudio "not found" para alguns SFX (pode ser asset ausente na
  cópia testada, não confirmado).
- Mapeamento de botão físico varia por device/CFW (R3/R2); o log mostra os
  eventos crus para ajustar.
- Sem "pré-aquecimento" de shaders — primeira vez pode engasgar (stutter),
  não é o mesmo que o bug de sobreposição (ver [11](11-ideias-preload-shader.md)).

## Próximos passos sugeridos

1. Confirmar Bug A no console (log `ammo X -> Y`).
2. Capturar log do Bug B com `EZ_WORLD_DEBUG=1` e identificar a hipótese.
3. Se for z-order residual: ajustar a regra (ou tornar permanente por tipo).
4. Se for posição/spawn: inspecionar `generateZombiePosition` e o
   `contentSize` do campo no momento do spawn.
5. Se for carregamento/textura: testar `EZ_NO_TEX_UNLOAD=1` e medir.
6. Limpar warnings e documentar mapeamento de botões por device.
