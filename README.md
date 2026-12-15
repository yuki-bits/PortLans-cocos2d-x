# PortLans cocos2d-x — base de conhecimento de ports

> **Status:** documentação real de um port em andamento, escrita a partir de
> um caso concreto rodando em **Anbernic RG35XX Plus / R36S (Knulli/ArkOS,
> ARM64, glibc, SDL2, Mali GLES2)**. Funciona em grande parte; ainda existem
> **bugs abertos** (documentados com honestidade em
> [status e bugs](docs/10-status-e-bugs.md)). Não é um motor automatizado.

Base de conhecimento aberta sobre como fazer um jogo **cocos2d-x 2.x** (build
Android ARM64: `lib*.so` + assets) rodar em portáteis Linux ARM64, **sem
Android e sem reescrever o jogo**. A estratégia é um **loader** (`ezloader`)
que carrega o `.so` original e faz a ponte entre o mundo Android/Bionic e o
mundo Linux/glibc/SDL2.

> **English (short):** Practical knowledge base for porting cocos2d-x 2.x
> Android ARM64 games (`.so` + assets) to ARM64 Linux handhelds by writing a
> small loader that bridges Bionic/Android (JNI, libc, log, EGL/GLES stubs)
> to glibc/SDL2/GLES on the device. Personal use only; no game files.

---

## Antes de tudo: leia isto

- **Uso pessoal.** Para portar **a sua cópia** do jogo para o **seu** aparelho.
- **Não distribua** APK, `.so` do jogo, assets, saves, chaves ou DRM. Este
  repositório contém **apenas documentação e o código do loader** (exemplo
  genérico) — nenhum arquivo de jogo.
- Os direitos do jogo pertencem ao autor original.
- Cada jogo cocos2d-x é diferente: versão da engine, JNI, plugins, formato de
  assets e lógica de cena variam. Não existe garantia universal.

---

## Comece por aqui

| # | Documento | Conteúdo |
|---|---|---|
| 00 | [Leia primeiro](docs/00-leia-primeiro.md) | a ideia, limites e regra de ouro |
| 01 | [Visão geral](docs/01-visao-geral.md) | as 3 camadas e como o loader funciona |
| 02 | [Anatomia de um jogo cocos2d-x Android](docs/02-anatomia-do-jogo.md) | APK, `lib/arm64-v8a`, assets, JNI, `.so` |
| 03 | [Build do loader](docs/03-build-do-loader.md) | toolchain, `aarch64-linux-gnu-gcc`, flags |
| 04 | [Bionic, JNI e símbolos](docs/04-bionic-jni-e-simbolos.md) | shims Bionic→glibc, JNIEnv fake, `dlopen` |
| 05 | [Vídeo, áudio e entrada](docs/05-video-audio-entrada.md) | SDL2, EGL/GLES2, cursor, gamepad/touch |
| 06 | [Hooks, HUD e cena](docs/06-hooks-hud-e-cena.md) | hookar CCSprite/CCNode para achar e controlar a UI |
| 07 | [Empacotamento e launcher](docs/07-empacotamento.md) | estrutura de pasta, `.sh`, `chmod`, zip |
| 08 | [Diagnóstico](docs/08-diagnostico.md) | `--check`, log, `dladdr`, gdb, o que olhar |
| 09 | [Checklist e erros a evitar](docs/09-checklist-e-erros.md) | o que fazer e o que NÃO fazer |
| 10 | [Status e bugs abertos](docs/10-status-e-bugs.md) | **onde paramos** e o que falta resolver |
| 11 | [Ideias: pré-aquecimento de shaders](docs/11-ideias-preload-shader.md) | tela de loading / cache (ideia, não implementada) |

Atalhos:

- **Primeira vez?** Leia [00](docs/00-leia-primeiro.md) e [01](docs/01-visao-geral.md).
- **O jogo não abre?** Vá para [04](docs/04-bionic-jni-e-simbolos.md) e [08](docs/08-diagnostico.md).
- **Botão/controle errado?** [05](docs/05-video-audio-entrada.md) e [06](docs/06-hooks-hud-e-cena.md).
- **Onde paramos / bugs?** [10](docs/10-status-e-bugs.md).

---

## O que já funcionou (no caso de referência)

- Carregar `libgnustl_shared.so` + o `.so` do jogo (ELF ARM64) com loader
  próprio + relocations; `unresolved imports: 0`.
- Exportar a tabela JNI que o jogo espera (28 símbolos) e fingir `JNIEnv` /
  `JavaVM` mínimos (strings, classes, métodos usados pelo jogo).
- Shims Bionic→glibc (pthread mutex/cond com tamanhos diferentes, `jmp_buf`,
  `sem_t`, locale, propriedades Android, log, etc.).
- Vídeo por SDL2 + EGL/GLES2 real (Mali) e áudio por SDL2_mixer.
- Loop de vida: `nativeInit(640,480)` → `nativeRender` por frame → input.
- Controles: D-pad/analógico → toque virtual com IDs fixos (andar/atirar/
  recarga/HUD), mapeamento de botões, modo Cursor ↔ Modo Fase.
- HUD: localizar botões reais do jogo na árvore de cena (sem coordenada fixa)
  e esconder sprites virtuais por hook de opacidade/draw.
- Lógica real de recarga: chamar `WeaponItemButton::select()` no botão já
  selecionado (equivale ao toque), em vez de tap cego por pixel.
- Diagnóstico de z-order: listar filhos do `BattleField` na ordem de pintura e
  subir o z do soldado se algum zumbi ficar acima (rede de segurança).

Confirmação objetiva: `./ezloader <pasta-do-jogo> --check` → 28/28 JNI,
0 imports não resolvidos.

---

## As três camadas

1. **Jogo** (`.so` + assets): **não mexer**. É a verdade.
2. **Loader/ponte** (C): shims, JNI fake, GLES/SDL, input, hooks — aqui mora
   o port.
3. **Launcher/pacote** (shell): escolhe paths, permissões, env, log.

Quando algo falha, descubra **em qual camada** está antes de mexer.

---

## Regras de ouro

1. **Não reescreva o jogo.** Faça o loader reproduzir o ambiente que o `.so`
   espera.
2. **Congele símbolos primeiro:** `--check` com 0 imports não resolvidos antes
   de tentar rodar.
3. **ABI importa:** tamanhos de `pthread_mutex_t` / `pthread_cond_t` / `sem_t`
   / `jmp_buf` Bionic ≠ glibc; use shims com o tamanho que o `.so` espera.
4. **Coordenada fixa quebra.** Leia a posição real dos botões na HUD/cena; não
   "chute" `(x,y)`.
5. **`dlopen` de símbolos por nome** (mangled C++) para chamar métodos do jogo
   quando precisar — mas confira a assinatura/ABI.
6. **Logue tudo que for hipótese.** Um `log.txt` do console vale mais que
   suposição.
7. **Nunca** coloque APK/assets/`.so` do jogo no repositório público.

---

## Estrutura do repositório

```text
PortLans-cocos2d-x/
├── README.md
├── docs/                     # base de conhecimento (00 a 11)
├── tools/
│   └── check_so.py           # inspeciona imports/exports do .so
├── index.md                  # página inicial da wiki (GitHub Pages)
├── _config.yml / _layouts/ / assets/
└── .github/                  # templates de issue
```

O loader de referência (`ezloader.c`) é descrito nos docs; adapte-o ao seu
jogo. Não inclua binários de jogos.
