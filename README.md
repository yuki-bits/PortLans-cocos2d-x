# PortLans cocos2d-x

Documentação técnica sobre a adaptação de aplicações Android ARM64 construídas com **cocos2d-x 2.x** para dispositivos portáteis Linux ARM64, utilizando um loader nativo como camada de compatibilidade.

O material registra um caso de referência e reúne procedimentos de análise, diagnóstico, integração de bibliotecas e mapeamento de controles. **Não é um port pronto, um emulador Android ou uma ferramenta de conversão automática.**

## Escopo

- Análise de bibliotecas ELF ARM64 e dependências nativas.
- Diferenças entre Bionic/Android e glibc/Linux.
- Integração de JNI, SDL2, EGL e OpenGL ES 2.0.
- Mapeamento de controles físicos para eventos de toque.
- Diagnóstico de inicialização, renderização, áudio e entrada.
- Empacotamento e execução em sistemas Linux para portáteis.

O caso documentado utiliza como referência dispositivos ARM64 como RG35XX Plus e R36S. O funcionamento depende do firmware, das bibliotecas disponíveis, do driver gráfico e das características de cada aplicação.

## Comece por aqui

| Documento | Conteúdo |
|---|---|
| [Leia primeiro](docs/00-leia-primeiro.md) | Escopo, requisitos e limitações |
| [Visão geral](docs/01-visao-geral.md) | Organização das camadas e fluxo de execução |
| [Anatomia do pacote Android](docs/02-anatomia-do-jogo.md) | APK, bibliotecas nativas, assets e JNI |
| [Build do loader](docs/03-build-do-loader.md) | Toolchain e compilação |
| [Bionic, JNI e símbolos](docs/04-bionic-jni-e-simbolos.md) | Compatibilidade de ABI e chamadas JNI |
| [Vídeo, áudio e entrada](docs/05-video-audio-entrada.md) | SDL2, EGL/GLES2 e controles |
| [Hooks, HUD e cena](docs/06-hooks-hud-e-cena.md) | Inspeção da árvore de cena e integração |
| [Empacotamento](docs/07-empacotamento.md) | Estrutura de diretórios e launcher |
| [Diagnóstico](docs/08-diagnostico.md) | Logs, símbolos e análise de falhas |
| [Checklist](docs/09-checklist-e-erros.md) | Verificações antes dos testes |
| [Status do caso de referência](docs/10-status-e-bugs.md) | Funcionalidades verificadas e pendências |
| [Pré-aquecimento de shaders](docs/11-ideias-preload-shader.md) | Possibilidades ainda não implementadas |

## Ferramenta disponível

O repositório inclui `tools/check_so.py`, um utilitário para inspecionar bibliotecas compartilhadas e listar dependências, símbolos JNI e referências relacionadas ao cocos2d.

Requisitos: Python 3, `file`, `aarch64-linux-gnu-readelf` e `aarch64-linux-gnu-nm`.

```sh
python3 tools/check_so.py caminho/para/libgame.so
```

O utilitário realiza inspeção estática. Ele não compila, adapta ou executa a biblioteca.

## Estado do trabalho

O material descreve um caso de referência em desenvolvimento. Os resultados e as limitações conhecidos estão registrados em [Status e bugs](docs/10-status-e-bugs.md) e na [matriz de compatibilidade](COMPATIBILIDADE.md).

O código-fonte do loader utilizado no caso de referência **não faz parte deste repositório**. As instruções e exemplos devem ser adaptados e validados no ambiente de destino.

## Segurança e uso dos arquivos

- Utilize apenas cópias e arquivos que você tenha direito de usar.
- Não publique APKs, bibliotecas proprietárias, assets, saves, chaves ou dados pessoais.
- Não envie credenciais, tokens ou arquivos de configuração privados para issues.
- Faça testes em cópias de trabalho e mantenha os arquivos originais preservados.
- Consulte [SECURITY.md](SECURITY.md) para comunicar problemas de segurança.

## Licença

O conteúdo original deste repositório é distribuído sob a licença MIT. Bibliotecas, ferramentas e tecnologias de terceiros mantêm suas próprias licenças e condições de uso. A licença deste repositório não concede direitos sobre aplicações, assets ou bibliotecas de terceiros.

---

Desenvolvimento e documentação: **YUKI BITS**.
