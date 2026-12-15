---
layout: default
title: PortLans cocos2d-x
description: Base de conhecimento para portar jogos cocos2d-x (Android ARM64 .so) para portáteis Linux ARM64 com um loader próprio.
readme: true
---

<section class="hero" id="inicio">
  <p class="eyebrow">Base de conhecimento · cocos2d-x / Android ARM64</p>
  <h1>PortLans<span>cocos2d-x</span></h1>
  <p class="lede">Como fazer um jogo <strong>cocos2d-x 2.x</strong> (build Android ARM64, <code>.so</code> + assets) rodar em portáteis Linux ARM64 — sem reescrever o jogo — usando um <strong>loader</strong> que faz a ponte entre Bionic/Android e glibc/SDL2.</p>
  <div class="actions">
    <a class="btn btn-primary" href="{{ site.baseurl }}/#comece-por-aqui">Ler a base <span aria-hidden="true">↗</span></a>
    <a class="btn btn-ghost" href="{{ site.github.repository_url }}/blob/main/docs/10-status-e-bugs.md">Status e bugs abertos</a>
  </div>
  <p class="hero-meta">ARM64 · ELF loader · Bionic→glibc · JNI fake · SDL2 · EGL/GLES2 · evdev</p>
</section>

<div class="doc-header">README completo</div>

{% include_relative README.md %}

<section class="section" id="mais">
  <div class="section-head"><span class="idx">→</span><h2>Mais no GitHub</h2></div>
  <div class="links">
    <a class="link-item" href="{{ site.github.repository_url }}/blob/main/docs/10-status-e-bugs.md"><span>Status real: onde paramos e bugs em investigação</span><span class="arrow">↗</span></a>
    <a class="link-item" href="{{ site.github.repository_url }}/blob/main/docs/09-checklist-e-erros.md"><span>Checklist e erros que quebram</span><span class="arrow">↗</span></a>
    <a class="link-item" href="{{ site.github.repository_url }}/issues"><span>Relatar um problema ou compatibilidade</span><span class="arrow">↗</span></a>
    <a class="link-item" href="https://github.com/yuki-bits"><span>Outros projetos PortLans</span><span class="arrow">↗</span></a>
  </div>
</section>
