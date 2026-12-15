#!/usr/bin/env python3
\"\"\"Inspeção rápida de um .so ARM64 (Android/cocos2d-x) ANTES de portar.

Uso:
  python3 tools/check_so.py libgame.so

Mostra: arquitetura, NEEDED, exports JNI, imports suspeitos (Bionic/Android),
e contagem de símbolos cocos2d. Não modifica nada.
\"\"\"
import os, re, subprocess, sys

def run(cmd):
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                       text=True)
    return p.stdout

def main():
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(2)
    so = sys.argv[1]
    if not os.path.isfile(so):
        print('arquivo não encontrado:', so); sys.exit(1)

    print('== file ==')
    print(run(['file', so]).strip())

    print('\n== NEEDED ==')
    for line in run(['aarch64-linux-gnu-readelf','-d',so]).splitlines():
        if 'NEEDED' in line or 'SONAME' in line:
            print(line.strip())

    nm = run(['aarch64-linux-gnu-nm','-D',so]).splitlines()
    imports = [l.split()[-1] for l in nm if l.startswith(' '*8) or ' U ' in l]
    exports = [l.split()[-1] for l in nm if ' T ' in l or ' D ' in l or ' B ' in l]

    jni = [s for s in exports if s.startswith('Java_')]
    cocos = [s for s in exports+imports if 'cocos2d' in s]
    bionic = [s for s in imports if any(x in s for x in (
        '__android_log','__system_property','AAsset','ASensor','OpenSLES','SLES_'))]

    print(f'\n== JNI exports ({len(jni)}) ==')
    for s in sorted(jni)[:60]:
        print(' ', s)
    if len(jni) > 60: print('  ... (%d total)' % len(jni))

    print(f'\n== imports Bionic/Android suspeitos ({len(bionic)}) ==')
    for s in sorted(set(bionic)):
        print(' ', s)

    print(f'\n== símbolos com "cocos2d" (amostra, total {len(cocos)}) ==')
    for s in sorted(set(cocos))[:30]:
        print(' ', s)

    print('\n== resumo ==')
    print(' imports:', len(imports))
    print(' exports:', len(exports))
    print(' JNI    :', len(jni))
    print(' cocos2d refs:', len(cocos))

if __name__ == '__main__':
    main()
