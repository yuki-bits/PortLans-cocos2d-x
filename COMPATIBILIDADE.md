# Compatibilidade

Matriz de compatibilidade do **caso de referência** (um jogo cocos2d-x 2.x,
ARM64). Cada jogo e cada device podem variar.

| Aparelho / CFW | Status | Observações |
|---|---|---|
| Anbernic RG35XX Plus / Knulli (H700, ARM64) | **testado (parcial)** | Jogo sobe, menu, áudio, fase jogável. Bugs abertos: recarga a confirmar no hardware; sprites de inimigo sobrepondo personagem (mitigação no loader, aguardando confirmação). |
| R36S / ArkOS / dArkOS (ARM64) | esperado (mesmo perfil) | Mesmo SoC/classe em muitos modelos; validar SDL/EGL, mapeamento de botões e log. |
| Outros ARM64 glibc + SDL2 + GLES2 | possível | Requer glibc compatível com o loader e driver GLES2/EGL funcional. |

## Como reportar

Abra uma issue com:
- aparelho + CFW + versão;
- `log.txt` do loader;
- se possível `EZ_WORLD_DEBUG=1` + `EZ_TOUCH_DEBUG=1`;
- descrição exata do bug (o que, quando, qual inimigo/ação).

Sem arquivos de jogo.
