# 11 — Ideia: pré-aquecimento de shader / tela de loading

> **Status: IDEIA, não implementada.** Registrada aqui para quem quiser
> evoluir o loader.

## A pergunta

"Compilar/carregar os shaders antes (como alguns sistemas fazem) resolveria
bugs visuais, e daria para mostrar uma tela de loading com barra de progresso
só na primeira vez?"

## Resposta curta

- **Resolveria o bug de zumbi sobrepondo o personagem?** Provavelmente **não**.
  Shader é programa de GPU (como desenhar). Atraso de compilação de shader
  causa *stutter/engasgo* no primeiro efeito, não troca de ordem de sprites.
  A sobreposição é z-order/posição/efeito (ver [10](10-status-e-bugs.md)).
- **Resolveria engasgo na primeira vez?** Possivelmente sim, se o gargalo for
  compilação de shader.
- **Tela de loading preta e branca ("só na primeira vez")?** Dá para fazer no
  loader; a barra "real" depende de saber o total.

## Caminhos possíveis

### 1. Interceptar compilação de shader (GL)
Hookar `glShaderSource` / `glCompileShader` / `glLinkProgram` via `dlsym`/wrapper:
- registrar cada shader que o jogo compila;
- salvar binário do programa se o driver suportar.

### 2. Cache de binário de programa (o que dá "só na primeira vez")
Usar `glGetProgramBinary` / `glProgramBinary` (extensão
`GL_OES_get_program_binary` / `ARB_get_program_binary` quando existir):
- 1ª execução: compila, salva binários em disco;
- próximas: carrega binário → pula compilação.

Precisa confirmar suporte no driver Mali do device e compatibilidade do
binário entre boots/versões de driver.

### 3. Warmup forçado
Carregar cena/atlas/efeitos comuns numa passada inicial. Possível em parte,
mas arriscado (pode tocar som, mudar estado, consumir RAM) e não garante
100% dos shaders.

### 4. A barra de progresso
- **Real:** `n / total` quando existe lista conhecida (ex.: N shaders em
  cache para carregar). Precisa e honesta.
- **Por etapas:** carregar X recursos conhecidos e avançar por etapa.
- **Indeterminada:** animação vai-e-volta (fácil, não informa tempo real).

Para "tempo real" de verdade seria preciso medir custo por item e estimar; o
mais honesto é barra por contagem de itens conhecidos + texto
"primeira inicialização".

## Observação de UX

Uma tela preta e branca com "primeira inicialização, isso pode levar um
tempo" é útil e simples de implementar no próprio loader (SDL2/GLES),
desde que não prometa tempo exato sem medição real.

## Relação com os bugs atuais

- Se o bug for **engasgo** no primeiro efeito → este caminho ajuda.
- Se o bug for **sprite sobrepondo** → este caminho não é a correção; usar o
  diagnóstico de z-order/posição em [10](10-status-e-bugs.md).
