# 04 — Bionic, JNI e símbolos

Esta é a parte que decide se o `.so` carrega.

## 1. Diferenças Bionic × glibc (ABI)

O jogo foi compilado contra o NDK (Bionic). Algumas structs têm **tamanho
diferente** em glibc:

| tipo | Bionic (arm64) | glibc (arm64) | risco |
|---|---:|---:|---|
| `pthread_mutex_t` | 40 B | 48 B | corrupção de memória |
| `pthread_cond_t`  | 48 B | 48 B (mas layout difere) | deadlock/UB |
| `pthread_attr_t`  | 56 B | 64 B | overflow |
| `sem_t`           | 16 B | 32 B | overflow |
| `jmp_buf`         | 192/256 B (Bionic) | 200 B + mask | corrupção de pilha |

**O que fazer:** mantenha um bloco de memória do *tamanho que o Bionic espera*
(o que o `.so` aloca/embute) e, por dentro, chame as funções glibc usando um
objeto glibc real guardado separadamente (ou um mapeamento cuidadoso). Para
mutex/cond/sem, um padrão que funciona é: reservar o tamanho Bionic e
guardar o objeto glibc real logo após, ou numa tabela lateral.

Sintomas de shim errado: crash aleatório, deadlock, `SIGSEGV` em pthread.

## 2. Símbolos Bionic comuns a prover

- log: `__android_log_print`, `__android_log_vprint`, `__android_log_write`;
- propriedades: `__system_property_get` (retorne valores razoáveis: `ro.build.version.sdk`, `ro.product.model`...);
- libc: `__ctype_get_mb_cur_max`, `__assert2`, `arc4random` (ou use getrandom);
- memoria: `memalign`/`valloc` (mapeie para `posix_memalign`).

Dica: faça um shim que **loga o nome** do símbolo desconhecido e retorna 0;
isso acelera a descoberta.

## 3. Loader ELF e relocations

Para AArch64 você precisa tratar, no mínimo:

- `R_AARCH64_ABS64`, `R_AARCH64_GLOB_DAT`, `R_AARCH64_JUMP_SLOT` (S + A)
- `R_AARCH64_RELATIVE` (B + A)
- `R_AARCH64_64` (S + A)
- `R_AARCH64_TLS_TPREL64` / TLS (se o `.so` usar TLS)

Resolva símbolos na ordem: exports dos `.so` já carregados → shims da tabela
→ `dlsym(RTLD_DEFAULT, name)`. Logue os não resolvidos.

## 4. JNI fake

O jogo chama Java via `JNIEnv*`. Você não tem JVM: implemente a **tabela de
funções** do JNIEnv (struct de ponteiros) com as funções que o jogo usa.

Mínimo comum:
- versão/refs: `GetVersion`, `NewGlobalRef`, `DeleteGlobalRef/LocalRef`;
- classes: `FindClass`, `GetMethodID`, `GetStaticMethodID`, `GetFieldID`;
- strings: `NewStringUTF`, `GetStringUTFChars`, `ReleaseStringUTFChars`;
- chamadas: `Call*Method`, `CallStatic*Method` (Void/Boolean/Int/Object/...);
- arrays: `NewByteArray`, `GetByteArrayElements`, etc. (se o jogo usar).

**Técnica que funciona:** em cada `Call*Method`, logue
`classe.método(assinatura)` e retorne um valor padrão seguro (0/NULL). Rode o
jogo, leia o log, e implemente de verdade só os métodos que importam
(caminho de save, tamanho de tela, compra/ads → stub inofensivo).

## 5. JavaVM fake

Implemente `GetEnv` retornando seu JNIEnv fake, `AttachCurrentThread` ok.
Alguns jogos chamam `JNI_OnLoad(JavaVM*, ...)` — se existir, chame.

## 6. Métodos Java que quase sempre importam

- caminho dos assets/save (`getFilesDir`, `getPackageName`) → retorne o
  diretório real da pasta do jogo no SD;
- `getSystemService` / info de tela → valores fixos;
- áudio/pause/resume → encaminhe para SDL_mixer / seu estado;
- billing/ads/analytics → **stub** que retorna "não disponível" sem crash.

Nunca faça um stub que bloqueie a thread principal.

Próximo: [05 — Vídeo, áudio e entrada](05-video-audio-entrada.md).
