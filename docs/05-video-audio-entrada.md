# 05 — Vídeo, áudio e entrada

## Vídeo: SDL2 + EGL/GLES2

1. `SDL_Init(SDL_INIT_VIDEO|SDL_INIT_GAMECONTROLLER|SDL_INIT_AUDIO)`;
2. crie janela 640x480 (ou a resolução lógica do jogo);
3. obtenha `EGLDisplay/Surface/Context` (GLES2) compatível com o driver
   (Mali no RG35XX). Em muitos CFWs funciona via SDL2 + EGL nativo;
4. `glViewport(0,0,w,h)` e chame `nativeInit(w,h)`;
5. por frame: `nativeRender()` e `eglSwapBuffers`.

Notas:
- mantenha o estado GL **limpo** antes de desenhar overlays próprios (cursor):
  desabilite depth test/cull desnecessário, ajuste blend, restaure.
- se desenhar um cursor por cima, restaure o estado GL depois (o jogo não
  espera que você mexeu no contexto).

## Áudio: SDL2_mixer

- inicialize `Mix_OpenAudio(44100, MIX_DEFAULT_FORMAT, 2, 1024)`;
- encaminhe os métodos Java/JNI de som (play/pause/resume música/efeito) para
  Mix_*; se o jogo usa OpenSL ES via `.so`, você precisará stubs de OpenSLES
  ou redirecionar — depende do jogo.

## Entrada

O console não tem touch. O jogo espera `nativeTouchesBegin/Move/End` (ou
similar). Estratégia:

- modo **Fase** (jogo): D-pad vira toque contínuo (id 0 = movimento),
  botão de tiro = toque (id 1), recarga = toque (id 2) / chamada direta,
  HUD = id 3;
- modo **Cursor** (menu): D-pad move um cursor virtual, A confirma (tap).

### IDs de toque fixos

Cocos2d-x rastreia toques por **id**. Não reutilize o mesmo id para ações
diferentes ao mesmo tempo. Ex.:

```c
#define TID_MOVE   0
#define TID_FIRE   1
#define TID_RELOAD 2
#define TID_HUD    3
```

### Troca esquerda→direita sem soltar

Se o jogador segura esquerda e aperta direita, mande `End` do id de movimento
na posição antiga e `Begin` na nova (ou o jogo "gruda" andando).

### Não envie BACK no menu sem querer

Alguns jogos tratam `KEYCODE_BACK` como "sair/fechar cena". Mapeie Select/Back
com cuidado; ofereça `Select+Start` para sair do loader.

### Dica real: modo automático

Detecte a cena (ponteiro global da cena de batalha no `.so`, se existir) para
alternar Cursor↔Fase automaticamente. Fallback manual: um botão (ex.: R1).

Próximo: [06 — Hooks, HUD e cena](06-hooks-hud-e-cena.md).
