# Changelog (port de referência)

Registro honesto do que foi feito. Sem nomes de jogo.

## 2026-12-08b — mitigação de z-order + pacote
- Rede de segurança `ez_enforce_soldier_top()`: a cada ~0,5 s sobe o z do
  soldado se algum filho `Zombie` do `BattleField` estiver com `z >=` o dele.
- Diagnóstico `EZ_WORLD_DEBUG=1` ampliado: posição/distância dos filhos
  `other` (efeitos/sangue) e corpo do zumbi (`+400`).
- Correção do cálculo de vptr para comparação Itanium (`_ZTV* + 16`).
- `--check` OK (0 imports, 28/28 JNI).

## 2026-12-08a — recarga real + diagnóstico
- Select/X/Y passam a chamar `WeaponItemButton::select()` no botão
  selecionado (caminho real de compra de munição), em vez de tap fixo.
- Log mostra `ammo X -> Y`.
- `EZ_WORLD_DEBUG=1` (ordem de pintura do `BattleField`, z/pos do soldado e
  inimigos).
- `EZ_GL_DEPTH_DISABLE` configurável.

## 2026-12-07 — jogável
- Cena de batalha detectada (`g_pBattleScene`), modo Cursor↔Fase automático.
- HUD lida da árvore real (`UIBoard`): L1 arma, R2 mech, L2 habilidades,
  Start pausa, fire por posição real.
- Toque multi-id (move/fire/reload/HUD); esquerda→direita sem soltar.
- Botões virtuais ocultos por hook de opacidade/draw (sem `setVisible`).
- Cursor some na fase, volta em diálogos/pausa/morte.

## 2026-12-06 — base
- Loader ELF AArch64, relocations, shims Bionic→glibc.
- JNIEnv/JavaVM fake; 28 símbolos JNI.
- SDL2 + EGL/GLES2 + SDL2_mixer; `nativeInit`/`nativeRender` no loop.
- `--check` com 0 imports não resolvidos.
