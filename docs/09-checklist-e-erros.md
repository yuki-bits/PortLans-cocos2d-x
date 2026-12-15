# 09 — Checklist e erros a evitar

## Checklist antes de testar no console

- [ ] `--check` passa com 0 imports não resolvidos.
- [ ] JNI exports do jogo todos resolvidos.
- [ ] Loader compilado contra glibc compatível com o CFW.
- [ ] Pasta tem `libgame.so`, dependências (`libgnustl_shared.so` etc.) e assets.
- [ ] `nativeInit` chamado com o tamanho que o jogo espera.
- [ ] `ezloader` com permissão de execução (launcher faz `chmod +x`).
- [ ] Log redirecionado para arquivo.

## Erros que custam tempo

| Sintoma | Causa provável | Confirmação |
|---|---|---|
| `GLIBC_2.xx not found` | loader compilado em glibc nova | `readelf -V ezloader` |
| unresolved import X | shim faltando | `--check` lista |
| crash logo ao iniciar | tamanho de struct Bionic errado / JNI faltando | última linha do log + addr-load_base |
| tela preta, áudio toca | EGL/GLES/contexto errado ou `nativeRender` não chamado | loga swap/init |
| trava em loading | JNI bloqueando ou arquivo não encontrado | loga JNI e fopen/access |
| toque não funciona | coordenada fora / id errado / callback errado | loga touches |
| botão "funciona às vezes" | coordenada fixa; layout mudou | ler posição real do nó |
| personagem atrás de inimigo | z-order | logar zOrder dos filhos; subir soldado |
| só menus, fase quebrada | modo input errado / cena não detectada | logar ponteiro de cena |

## O que NÃO fazer

- Não reescreva lógica do jogo.
- Não distribua os arquivos do jogo.
- Não chute coordenadas de tela — leia da HUD.
- Não use `setVisible(false)` em nó que a lógica do jogo consulta; prefira
  opacidade.
- Não misture IDs de toque.
- Não compile contra glibc mais nova que a do CFW.
- Não confie em "funcionou no PC" — valide no console real.

Próximo: [10 — Status e bugs abertos](10-status-e-bugs.md).
