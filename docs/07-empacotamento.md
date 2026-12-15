# 07 — Empacotamento e launcher

## Estrutura da pasta no device

Exemplo (Knulli/ArkOS, sistema de ports):

```
/userdata/roms/ports/
  GameName.sh                 <- launcher (visível no menu)
  gamename/
    ezloader                  <- seu loader (executável)
    libgame.so                <- (do seu jogo, NÃO distribuir)
    libgnustl_shared.so       <- (do seu jogo/NDK)
    gamename.apk / assets/    <- assets
    ezloader.env              <- (opcional) overrides de debug
```

Nomes genéricos aqui; no seu device use nomes que façam sentido para você.
**Não publique** essa pasta com os arquivos do jogo.

## Launcher (.sh)

Responsabilidades:
- resolver o diretório do jogo;
- `chmod +x` no loader se necessário (cartão SD FAT/exFAT perde permissão);
- exportar variáveis (ex.: `SDL_AUDIODRIVER`, `HOME`/save path);
- opcional: `source ezloader.env` se existir (para debug no console);
- rodar `./ezloader .` e redirecionar log:

```sh
#!/bin/sh
cd "$(dirname "$0")/gamename" || exit 1
chmod +x ./ezloader 2>/dev/null
export SDL_GAMECONTROLLERCONFIG="..."
# source ./ezloader.env 2>/dev/null
./ezloader . > log.txt 2>&1
```

Ajuste ao CFW (alguns usam `control.txt`/`gptokeyb`/`run-pm`); o essencial é
o working dir correto e o log.

## Permissão no SD

`/mnt/sdcard`/exFAT pode ignorar `chmod`. O launcher deve aplicar `chmod +x`
em runtime; no zip, guarde o bit de execução (modo 0755).

## zip de entrega (pessoal)

Ao gerar o zip, inclua o bit executável:

```python
# exemplo de ideia: ZipInfo com external_attr = 0o100755 << 16
```

Confirme com `zipinfo -l pacote.zip`.

## O que NÃO colocar no repositório/pacote público

- APK, `.so` do jogo, assets, músicas, texturas;
- saves com dados pessoais;
- chaves/credenciais.

Próximo: [08 — Diagnóstico](08-diagnostico.md).
