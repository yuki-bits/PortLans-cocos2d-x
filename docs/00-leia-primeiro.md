# 00 — Leia primeiro

Esta documentação registra, com honestidade, como portar um jogo
**cocos2d-x 2.x** (build Android ARM64) para um portátil Linux ARM64
(ex.: RG35XX / R36S rodando Knulli ou ArkOS) usando um **loader** próprio.

É baseada num port real, **em andamento**: o jogo já sobe, renderiza, toca
áudio e responde a controles; ainda há bugs abertos (veja
[10 — Status e bugs abertos](10-status-e-bugs.md)).

## Para quem é

- Quem tem a **sua própria cópia** de um jogo Android ARM64 feito em cocos2d-x
  e quer rodar no seu portátil Linux.
- Quem sabe C básico e consegue ler log/símbolos; não precisa ser especialista
  em engine.

## O que este repositório NÃO é / NÃO tem

- Não é um port pronto de "qualquer jogo".
- Não é um emulador Android.
- **Não contém** APK, `.so` do jogo, assets, músicas, texturas, saves nem
  chaves. Você usa os seus arquivos localmente.
- Não remove DRM. Só funciona com cópias que você obteve legalmente.

## A ideia central

Um jogo cocos2d-x para Android é, no fundo, um binário nativo
`libgame.so` (ELF ARM64) + assets. No Android ele espera:

- libc/propriedades/log do **Bionic**;
- **JNI** (`JNIEnv`/`JavaVM`) para falar com Java (caminhos, áudio, compra,
  pause, etc.);
- **EGL/GLES2** e entrada por touch;

No portátil Linux nós temos **glibc**, **SDL2** e **GLES2/EGL** do driver.
O loader:

1. carrega o `.so` (e dependências como `libgnustl_shared.so`);
2. resolve símbolos, fornecendo shims Bionic→glibc e stubs;
3. exporta a tabela JNI que o `.so` procura;
4. cria janela/contexto (SDL2 + EGL/GLES2), chama `nativeInit`/`nativeRender`;
5. traduz gamepad/teclado em toques e chama os callbacks nativos.

O jogo não é modificado.

## Regra de ouro

> **Nunca chute coordenada fixa; nunca reescreva o jogo.** 
> Descubra o que o jogo espera (símbolos, offsets, árvore de cena) e
> reproduza isso no loader.

Próximo: [01 — Visão geral](01-visao-geral.md).
