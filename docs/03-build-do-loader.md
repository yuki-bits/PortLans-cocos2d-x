# 03 — Build do loader

## Toolchain

O loader é um binário Linux ARM64 (aarch64) em C. Compile num host x86_64 com
cross-compiler, ou nativo num ARM64:

```sh
# cross (Debian/Ubuntu)
sudo apt install gcc-aarch64-linux-gnu

# build
aarch64-linux-gnu-gcc -O2 -Wall -Wextra -g -std=c11 \
  -D_GNU_SOURCE -rdynamic -no-pie \
  -o ezloader ezloader.c -ldl -lm -lpthread
```

Notas:
- `-rdynamic` / `-no-pie`: facilita resolver símbolos e depurar (backtrace).
- `-ldl -lm -lpthread`: o loader usa dlopen/dlsym e pthread.
- **Não** linke contra bibliotecas Android; SDL2/GLES/EGL são carregados em
  runtime com `dlopen` (o device fornece).

## Onde compilar importa (glibc)

O binário do loader linka na glibc do sistema onde foi compilado. Para rodar
no CFW do portátil, compile contra uma glibc **<=** a do device (ex.: glibc
2.29/2.31 é comum em ArkOS/Knulli). Sintoma de erro: `GLIBC_2.xx not found`.
Solução: compilar num rootfs/chroot compatível (Debian bullseye/buster arm64)
ou num container com glibc antiga.

## Estrutura do código (referência)

Um `ezloader.c` monolítico (mais fácil de auditar) costuma ter:

- util/log (`ez_log`);
- loader ELF mínimo (mmap, PT_LOAD, relocations AArch64, `DT_NEEDED`);
- tabela de shims (Bionic/libc/log/prop/android) → funções locais;
- JNI fake (`JNIEnv` com tabela de funções, `JavaVM`, `NewStringUTF`, etc.);
- resolução das  N funções `Java_*` do jogo;
- init SDL2/EGL/GLES2 + loop `nativeRender`;
- input (SDL events → touch/key nativos);
- hooks opcionais (cocos2d) para HUD/cena.

## Modo `--check` (obrigatório)

Implemente um modo que **carrega e reloca** mas NÃO chama construtores/JNI:

```sh
./ezloader ./pasta-do-jogo --check
```

Saída esperada:
```
mapped libgame.so: base=0x... size=... syms=...
unresolved imports in libgame.so: 0
JNI symbols: 28/28 exported
=== CHECK complete ===
```

Só avance para "rodar de verdade" quando isso estiver em 0 imports.

## Teste no desktop (limitado)

No desktop x86_64 você não roda um `.so` ARM64. Em ARM64 desktop/VM dá para
testar parte do fluxo, mas EGL/GLES do Mali difere do PC; a validação real é
no console. Use `--check` local para validar carga/relocations.

Próximo: [04 — Bionic, JNI e símbolos](04-bionic-jni-e-simbolos.md).
