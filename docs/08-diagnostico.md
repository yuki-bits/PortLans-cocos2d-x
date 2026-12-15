# 08 — Diagnóstico

## 1. `--check` primeiro

```sh
./ezloader ./gamedir --check
```

Deve mostrar:
- bibliotecas carregadas;
- `unresolved imports in libgame.so: 0` (ou listar os faltantes);
- `JNI symbols: NN/NN exported`.

Se houver import faltando, crie um shim e rode de novo.

## 2. Log sempre

Redirecione para arquivo (no console você não vê stdout fácil):

```sh
./ezloader . > log.txt 2>&1
```

No loader, logue:
- cada símbolo shim chamado (contado, primeiras N vezes);
- cada método JNI chamado (`classe.metodo assinatura`);
- eventos de input (botão/axis, com id);
- cena atual / mudanças de modo;
- erros GL/EGL/SDL.

## 3. Descobrir símbolos/offsets

No host, com o `.so` original:

```sh
aarch64-linux-gnu-nm -D libgame.so | grep Weapon
aarch64-linux-gnu-objdump -T libgame.so | grep select
aarch64-linux-gnu-objdump -d --disassemble=_ZN16WeaponItemButton6selectEv libgame.so | head
aarch64-linux-gnu-readelf -S libgame.so   # offsets de seções
```

Para achar globais (ponteiros de cena): `nm -D` e depois confirme no
disassembly quem escreve/lê.

## 4. Crash / segfault

- rode com log até o fim; última linha = pista.
- confira se o crash é em endereço dentro do `.so` (`load_base + offset`) —
  use o mapa: `offset = addr_crash - load_base`.
- `gdb --args ./ezloader .` no device (se houver gdb) ou no chroot ARM64.
- causas comuns: struct Bionic com tamanho errado, JNIEnv faltando função,
  assinatura de chamada errada, ponteiro nulo de cena antes da hora.

## 5. Renderiza mas input não funciona

- logue eventos SDL crus (tipo, botão/axis);
- logue as chamadas `nativeTouchesBegin/Move/End` que você emite;
- confirme que o id do toque é consistente (Begin/End com mesmo id);
- confirme coordenadas dentro do viewport do jogo.

## 6. "Funciona no menu, quebra na fase"

Quase sempre: você está mandando input do modo errado (cursor vs fase), ou
um diálogo pausou a cena. Detecte o estado real (ponteiro de cena / flag de
diálogo) em vez de assumir.

Próximo: [09 — Checklist e erros](09-checklist-e-erros.md).
