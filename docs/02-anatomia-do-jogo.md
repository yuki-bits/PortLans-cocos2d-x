# 02 — Anatomia de um jogo cocos2d-x (Android ARM64)

## O que vem no APK

Um APK é um zip. O que importa:

```
lib/arm64-v8a/
  libgame.so              <- o jogo (cocos2d-x + lógica)  **alvo**
  libgnustl_shared.so     <- STL (libstdc++ do NDK antigo) / ou libc++_shared
  (outros .so: áudio, ads, etc.)
assets/
  ...                     <- texturas, plist, sons, scripts, dados
AndroidManifest.xml
classes.dex               <- Java (Activity, billing, ads) — vamos fingir via JNI
```

Você só precisa do `lib/arm64-v8a/` e dos `assets/` (ou o APK extraído) na
pasta de trabalho do loader. **Não copie isso para o repositório público.**

## Como confirmar que é cocos2d-x

```sh
strings libgame.so | grep -i cocos2d | head
aarch64-linux-gnu-nm -D libgame.so | grep cocos2d | head
```

Nomes típicos: `cocos2d::CCSprite`, `CCDirector`, `CCNode::addChild`,
`CCTextureCache`, `CCLayer`. Em cocos2d-x 2.x os nomes têm prefixo `CC*`.

## Descobrir dependências e símbolos

```sh
aarch64-linux-gnu-readelf -d libgame.so | grep NEEDED
aarch64-linux-gnu-nm -D libgame.so | grep " U " | head    # imports
aarch64-linux-gnu-nm -D libgame.so | grep Java_           # JNI exports
```

- `NEEDED liblog.so` / `libandroid.so` / `libGLESv2.so` / `libOpenSLES.so` →
  você vai prover shims/stubs.
- `Java_com_..._nativeInit` → são os pontos de entrada que o Android chamaria.

## Assets e caminho

O jogo monta caminhos relativos a um "resource path" passado pelo Java. No
loader você descobre isso lendo as strings do `.so` e observando quais paths
o jogo tenta abrir (logue `fopen`/`access` no shim) e então aponta
`nativeSetPaths` (ou equivalente) para a pasta onde estão os assets.

## Versão do cocos2d-x

Este guia foi validado com um jogo **cocos2d-x 2.x** (API `CC*`, `SEL_*`,
`CCNode` com filhos em `CCArray`, zOrder inteiro). cocos2d-x 3.x muda nomes
(`Node`, `Sprite`, `Vec2`) e parte da árvore — os conceitos do loader são os
mesmos, os nomes/offsets não.

Próximo: [03 — Build do loader](03-build-do-loader.md).
