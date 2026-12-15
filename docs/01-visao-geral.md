# 01 — Visão geral

## As três camadas

1. **Jogo** (`.so` + `assets/`/`.apk`): a lógica real. Não mexa.
2. **Loader/ponte** (`ezloader`, em C): carrega o `.so`, finge Android/JNI,
   cria vídeo/áudio/input e espelha as chamadas.
3. **Launcher/pacote** (`.sh`): `cd` na pasta certa, exporta env, garante
   permissão de execução, roda o loader e guarda log.

Quando falhar, identifique a camada: *não carregou?* (2) *carregou mas tela
preta?* (2) *tocou mas sem controle?* (2) *não acha arquivo?* (2/3) *não
executa no CFW?* (3).

## Fluxo de execução

```
launcher.sh
  └─ ezloader <dir-do-jogo>
       ├─ dlopen SDL2 / SDL2_mixer / GLESv2 / EGL
       ├─ mmap + carrega libgnustl_shared.so (ELF loader próprio)
       ├─ mmap + carrega libgame.so, aplica relocations
       │    └─ símbolos não resolvidos -> shims/stubs (Bionic, log, props...)
       ├─ resolve JNI exports (RegisterNatives / nomes JNI)
       ├─ cria janela SDL2 + contexto EGL/GLES2 (640x480)
       ├─ monta JNIEnv/JavaVM fake
       ├─ chama JNI_OnLoad / nativeSetPaths / nativeInit(w,h)
       └─ loop:
            ├─ poll SDL (gamepad/teclado/quit)
            ├─ traduz input -> nativeTouches*/nativeKeyDown
            ├─ nativeRender()
            ├─ hooks/ajustes (HUD, modo cursor/fase, diagnósticos)
            └─ swap buffers
```

## Por que um loader próprio (e não só `dlopen`)?

- O `.so` foi linkado contra **Bionic** (Android). Símbolos como
  `__android_log_print`, `__system_property_get`, versões `pthread_*` com
  tamanhos de struct diferentes precisam ser atendidos.
- `dlopen` puro até carrega, mas relocations/símbolos faltantes quebram; e
  você perde o controle de onde resolver cada símbolo (glibc vs shim).
- O loader permite **interpor** funções (hook) para observar e corrigir
  comportamento (ex.: ocultar botão da HUD, capturar o momento em que a cena
  de batalha é criada).

## O que você precisa descobrir do seu jogo

- nome do `.so` principal e das dependências (`readelf -d`);
- símbolos JNI exportados (`nm -D libgame.so | grep Java_`);
- métodos Java que o jogo chama via JNI (strings/métodos vistos no log);
- tamanho de tela que o jogo espera (geralmente no `nativeInit`);
- como o input é entregue (touch? key? ambos?).

Próximo: [02 — Anatomia do jogo](02-anatomia-do-jogo.md).
